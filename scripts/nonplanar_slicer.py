"""
Non-planar slicing support for the STL to GCode Converter.

This module implements non-planar slicing for the top layers of a print:
instead of flat layers, the toolpath Z coordinates are modulated so they
follow the model's top surface. This removes the stair-stepping effect on
shallow curved surfaces (domes, ramps, fillets).

The approach (as used by research such as Ahlers et al., "3D Printing of
Nonplanar Layers for Smooth Surface Generation"):

1. The model's upper surface is rasterized into an XY height field
   ``s(x, y)`` = highest mesh Z above each point.
2. The last ``num_layers`` planar layers are replaced by layers offset
   below the surface: layer ``i`` (1..N counting from the transition
   plane) is deposited at ``z_i(x, y) = s(x, y) - (N - i) * layer_height``.
3. Where the surface dips deeper than the transition plane, heights are
   clamped so the toolpath never goes below the already-printed planar
   material.
4. The height field is slope-limited and smoothed so the nozzle does not
   collide with previously deposited material.
"""

import math
import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class NonPlanarAnalysis:
    """Result of analysing a mesh for non-planar slicing feasibility."""

    feasible: bool = False
    z_top: float = 0.0
    transition_z: float = 0.0
    max_surface_slope_deg: float = 0.0
    max_amplitude: float = 0.0
    coverage: float = 0.0  # fraction of grid cells covered by the surface
    warnings: List[str] = field(default_factory=list)


class NonPlanarSlicer:
    """
    Generates non-planar top-layer toolpaths that follow a mesh surface.

    The slicer builds a rasterized height field of the model's top surface,
    then modulates the Z coordinate of planar toolpaths so the deposited
    material conforms to the surface while keeping a constant layer
    thickness below it.
    """

    def __init__(
        self,
        vertices: np.ndarray,
        faces: Optional[np.ndarray] = None,
        layer_height: float = 0.2,
        num_layers: int = 4,
        max_slope_deg: float = 30.0,
        resolution: float = 0.5,
        smoothing_passes: int = 3,
        z_hop: float = 0.0,
    ):
        """
        Initialize the non-planar slicer.

        Args:
            vertices: (N, 3) array of mesh vertices
            faces: Optional (M, 3) array of triangle vertex indices. When
                omitted, vertices are interpreted as triangle soup
                (every 3 consecutive vertices form a face).
            layer_height: Nominal layer height in mm
            num_layers: Number of top layers to convert to non-planar
            max_slope_deg: Maximum allowed slope of the modulated surface
                (degrees); higher values risk nozzle collisions
            resolution: XY resolution of the surface height field in mm
            smoothing_passes: Number of smoothing passes applied to the
                height field
            z_hop: Extra Z lift applied to travel moves during modulation
        """
        self.layer_height = float(layer_height)
        self.num_layers = max(1, int(num_layers))
        self.max_slope_deg = float(max_slope_deg)
        self.resolution = max(0.05, float(resolution))
        self.smoothing_passes = max(0, int(smoothing_passes))
        self.z_hop = float(z_hop)

        self.vertices = np.asarray(vertices, dtype=float)
        if faces is None:
            n = len(self.vertices) - (len(self.vertices) % 3)
            self.faces = np.arange(n, dtype=np.int64).reshape(-1, 3)
        else:
            self.faces = np.asarray(faces, dtype=np.int64)

        self._height_field: Optional[np.ndarray] = None
        self._adj_field: Optional[np.ndarray] = None
        self._grid_bounds: Optional[Tuple[float, float, float, float]] = None
        self._z_top = 0.0
        self._analysis: Optional[NonPlanarAnalysis] = None

    # ------------------------------------------------------------------
    # Height field construction
    # ------------------------------------------------------------------
    def build_height_field(self) -> np.ndarray:
        """
        Rasterize the model's top surface into an XY height field.

        For every grid cell, stores the maximum mesh Z of the triangle
        covering that cell (barycentric interpolation of the triangle).
        Cells not covered by the surface contain NaN.

        Returns:
            (ny, nx) array of surface heights (NaN where uncovered)
        """
        verts = self.vertices
        if len(verts) == 0 or len(self.faces) == 0:
            raise ValueError("Empty mesh: cannot build surface height field")

        x_min, y_min = verts[:, 0].min(), verts[:, 1].min()
        x_max, y_max = verts[:, 0].max(), verts[:, 1].max()
        res = self.resolution

        nx = int(math.ceil((x_max - x_min) / res)) + 1
        ny = int(math.ceil((y_max - y_min) / res)) + 1
        field = np.full((ny, nx), np.nan, dtype=np.float64)

        tris = verts[self.faces]  # (M, 3, 3)
        eps = 1e-9

        for tri in tris:
            v0, v1, v2 = tri
            tx_min, ty_min = min(v0[0], v1[0], v2[0]), min(v0[1], v1[1], v2[1])
            tx_max, ty_max = max(v0[0], v1[0], v2[0]), max(v0[1], v1[1], v2[1])

            i0 = max(0, int((tx_min - x_min) / res))
            i1 = min(nx - 1, int(math.ceil((tx_max - x_min) / res)))
            j0 = max(0, int((ty_min - y_min) / res))
            j1 = min(ny - 1, int(math.ceil((ty_max - y_min) / res)))
            if i1 < i0 or j1 < j0:
                continue

            xs = x_min + np.arange(i0, i1 + 1) * res + res * 0.5
            ys = y_min + np.arange(j0, j1 + 1) * res + res * 0.5
            X, Y = np.meshgrid(xs, ys)  # (rows, cols)

            e1 = v1 - v0
            e2 = v2 - v0
            d00 = e1[0] * e1[0] + e1[1] * e1[1]
            d01 = e1[0] * e2[0] + e1[1] * e2[1]
            d11 = e2[0] * e2[0] + e2[1] * e2[1]
            denom = d00 * d11 - d01 * d01
            if abs(denom) < 1e-12:
                continue

            d20 = X - v0[0]
            d21 = Y - v0[1]
            p0 = d20 * e1[0] + d21 * e1[1]
            p1 = d20 * e2[0] + d21 * e2[1]
            w1 = (d11 * p0 - d01 * p1) / denom
            w2 = (d00 * p1 - d01 * p0) / denom
            w0 = 1.0 - w1 - w2

            inside = (w0 >= -eps) & (w1 >= -eps) & (w2 >= -eps)
            if not inside.any():
                continue

            z = w0 * v0[2] + w1 * v1[2] + w2 * v2[2]
            block = field[j0 : j1 + 1, i0 : i1 + 1]
            take = inside & (np.isnan(block) | (z > block))
            block[take] = z[take]

        self._height_field = field
        self._grid_bounds = (x_min, y_min, res, res)
        # The transition plane is relative to the true mesh top, not the
        # rasterized approximation which under-samples sharp peaks
        self._z_top = float(verts[:, 2].max())
        return field

    @property
    def z_top(self) -> float:
        """Highest Z of the mesh surface height field."""
        if self._height_field is None:
            self.build_height_field()
        return self._z_top

    @property
    def transition_z(self) -> float:
        """Z of the plane where the non-planar region begins."""
        return self.z_top - self.num_layers * self.layer_height

    # ------------------------------------------------------------------
    # Surface queries
    # ------------------------------------------------------------------
    def surface_height(self, x: float, y: float) -> float:
        """
        Interpolated surface height at (x, y).

        Args:
            x, y: Point coordinates in mm

        Returns:
            Bilinear-interpolated surface Z, or NaN if (x, y) is outside
            the covered surface region
        """
        if self._height_field is None:
            self.build_height_field()

        x_min, y_min, res, _ = self._grid_bounds
        fi = (x - x_min) / res - 0.5
        fj = (y - y_min) / res - 0.5
        field = self._height_field
        ny, nx = field.shape

        i0, j0 = int(math.floor(fi)), int(math.floor(fj))
        tx, ty = fi - i0, fj - j0

        accum = 0.0
        weight = 0.0
        for dj in (0, 1):
            for di in (0, 1):
                ii, jj = i0 + di, j0 + dj
                if 0 <= ii < nx and 0 <= jj < ny:
                    v = field[jj, ii]
                    if np.isfinite(v):
                        w = ((1 - tx) if di == 0 else tx) * (
                            (1 - ty) if dj == 0 else ty
                        )
                        accum += v * w
                        weight += w
        return accum / weight if weight > 0 else float("nan")

    def _adjusted_field(self) -> np.ndarray:
        """
        Surface field clamped to the transition plane and slope-limited.

        Cells deeper than ``transition_z`` are raised to it; the result is
        then relaxed so its gradient does not exceed ``max_slope_deg`` and
        smoothed for a uniform finish.
        """
        if self._height_field is None:
            self.build_height_field()

        field = self._height_field.copy()
        z_t = self.transition_z

        valid = np.isfinite(field)
        field[valid] = np.maximum(field[valid], z_t)

        # Slope limiting: iterative relaxation so each cell differs from its
        # lowest neighbour by at most resolution * tan(max_slope)
        max_step = self.resolution * math.tan(math.radians(self.max_slope_deg))
        if max_step > 0:
            for _ in range(64):
                prev = field.copy()
                down = np.roll(field, 1, axis=0)
                up = np.roll(field, -1, axis=0)
                left = np.roll(field, 1, axis=1)
                right = np.roll(field, -1, axis=1)
                for neighbour in (down, up, left, right):
                    ok = np.isfinite(neighbour)
                    lower = neighbour + max_step
                    field[ok & np.isfinite(field) & (field > lower)] = lower[
                        ok & np.isfinite(field) & (field > lower)
                    ]
                if np.allclose(
                    np.nan_to_num(field, nan=-1e30), np.nan_to_num(prev, nan=-1e30)
                ):
                    break
            # Edge rows rolled over are invalid; restore boundary cells
            field[0, :] = self._height_field[0, :]
            field[-1, :] = self._height_field[-1, :]
            field[:, 0] = self._height_field[:, 0]
            field[:, -1] = self._height_field[:, -1]
            valid = np.isfinite(field)
            field[valid] = np.maximum(field[valid], z_t)

        # Smoothing passes (3x3 box blur over covered cells)
        for _ in range(self.smoothing_passes):
            smoothed = field.copy()
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    if dj == 0 and di == 0:
                        continue
                    shifted = np.roll(field, (dj, di), axis=(0, 1))
                    ok = np.isfinite(shifted) & np.isfinite(field)
                    smoothed[ok] += (shifted[ok] - field[ok]) / 9.0
            field = np.where(np.isfinite(smoothed), smoothed, field)
            valid = np.isfinite(field)
            field[valid] = np.maximum(field[valid], z_t)

        return field

    # ------------------------------------------------------------------
    # Z modulation
    # ------------------------------------------------------------------
    def layer_index_for_z(self, z_nominal: float) -> Optional[int]:
        """
        Non-planar layer index for a nominal planar Z, or None when the
        layer is below the transition plane (left planar).

        Args:
            z_nominal: Nominal layer Z in mm

        Returns:
            Layer index in [1, num_layers], or None
        """
        z_t = self.transition_z
        if z_nominal <= z_t + 1e-9 or z_nominal > self.z_top + self.layer_height:
            return None
        idx = int(math.ceil((z_nominal - z_t) / self.layer_height - 1e-9))
        return max(1, min(self.num_layers, idx))

    def modulate_point(self, x: float, y: float, layer_index: int) -> float:
        """
        Non-planar Z for a toolpath point in the given layer.

        Args:
            x, y: Point coordinates in mm
            layer_index: Non-planar layer index (1 = lowest, just above the
                transition plane; num_layers = topmost)

        Returns:
            Modulated Z in mm
        """
        if self._adj_field is None:
            self._adj_field = self._adjusted_field()

        x_min, y_min, res, _ = self._grid_bounds
        fi = (x - x_min) / res - 0.5
        fj = (y - y_min) / res - 0.5
        field = self._adj_field
        ny, nx = field.shape

        i0, j0 = int(math.floor(fi)), int(math.floor(fj))
        tx, ty = fi - i0, fj - j0

        accum = 0.0
        weight = 0.0
        for dj in (0, 1):
            for di in (0, 1):
                ii, jj = i0 + di, j0 + dj
                if 0 <= ii < nx and 0 <= jj < ny:
                    v = field[jj, ii]
                    if np.isfinite(v):
                        w = ((1 - tx) if di == 0 else tx) * (
                            (1 - ty) if dj == 0 else ty
                        )
                        accum += v * w
                        weight += w

        s = accum / weight if weight > 0 else self.transition_z
        return s - (self.num_layers - layer_index) * self.layer_height

    def modulate_path(
        self, points: List[Tuple[float, float]], layer_index: int
    ) -> List[Tuple[float, float, float]]:
        """
        Convert a 2D toolpath of a nominal layer into a non-planar 3D path.

        Args:
            points: List of (x, y) toolpath points
            layer_index: Non-planar layer index (1..num_layers)

        Returns:
            List of (x, y, z) points with surface-conforming Z
        """
        return [(x, y, self.modulate_point(x, y, layer_index)) for x, y in points]

    def transform_gcode_layer(
        self, gcode_lines: List[str], layer_index: int
    ) -> List[str]:
        """
        Rewrite Z coordinates of a planar layer's G-code so it follows the
        surface. Travel moves (no extrusion) get an extra ``z_hop`` lift.

        Args:
            gcode_lines: G-code lines of a single layer
            layer_index: Non-planar layer index (1..num_layers)

        Returns:
            Transformed G-code lines
        """
        out: List[str] = []
        cur_x = cur_y = 0.0
        for raw in gcode_lines:
            parts = raw.split(";", 1)
            tokens = parts[0].split()
            if len(tokens) >= 2 and tokens[0] in ("G0", "G1"):
                params: Dict[str, str] = {}
                for tok in tokens[1:]:
                    if len(tok) >= 2:
                        params[tok[0].upper()] = tok[1:]
                if "X" in params or "Y" in params:
                    try:
                        x = float(params.get("X", str(cur_x)))
                        y = float(params.get("Y", str(cur_y)))
                    except ValueError:
                        out.append(raw)
                        continue
                    cur_x, cur_y = x, y
                    z = self.modulate_point(x, y, layer_index)
                    if "E" not in params and self.z_hop > 0:
                        z += self.z_hop
                    params["Z"] = f"{z:.3f}"
                    order = ("X", "Y", "Z", "E", "F")
                    rebuild = (
                        tokens[0]
                        + " "
                        + " ".join(f"{k}{params[k]}" for k in order if k in params)
                    )
                    if len(parts) > 1 and parts[1].strip():
                        rebuild += " ;" + parts[1]
                    out.append(rebuild)
                    continue
                elif "Z" in params:
                    # Z-only move inside a non-planar layer: modulate at the
                    # current XY position instead of the nominal plane
                    try:
                        z = self.modulate_point(cur_x, cur_y, layer_index)
                        params["Z"] = f"{z:.3f}"
                        rebuild = (
                            tokens[0]
                            + " "
                            + " ".join(
                                f"{k}{params[k]}"
                                for k in ("Z", "E", "F")
                                if k in params
                            )
                        )
                        if len(parts) > 1 and parts[1].strip():
                            rebuild += " ;" + parts[1]
                        out.append(rebuild)
                        continue
                    except ValueError:
                        out.append(raw)
                        continue
            out.append(raw)
        return out

    def modulate_gcode(self, gcode_lines: List[str]) -> List[str]:
        """
        Post-process generated G-code: transform every layer that lies in
        the non-planar top region. Layers are delimited by
        ``; Layer at Z=`` / ``; --- Layer at Z=`` comment markers.

        Args:
            gcode_lines: Full list of G-code lines

        Returns:
            G-code lines with non-planar top layers
        """
        if self._height_field is None:
            self.build_height_field()
        self._adj_field = self._adjusted_field()

        layer_re = re.compile(r"[Ll]ayer at Z\s*=\s*([-\d.]+)")
        result: List[str] = []
        buffer: List[str] = []
        current_index: Optional[int] = None

        def flush() -> None:
            nonlocal buffer
            if current_index is not None:
                result.extend(self.transform_gcode_layer(buffer, current_index))
            else:
                result.extend(buffer)
            buffer = []

        for raw in gcode_lines:
            m = layer_re.search(raw)
            if m:
                flush()
                buffer.append(raw)
                try:
                    current_index = self.layer_index_for_z(float(m.group(1)))
                except ValueError:
                    current_index = None
            else:
                buffer.append(raw)
        flush()
        return result

    # ------------------------------------------------------------------
    # Analysis
    # ------------------------------------------------------------------
    def analyze(self) -> NonPlanarAnalysis:
        """
        Analyse the mesh and report whether non-planar slicing is usable.

        Checks surface coverage in the non-planar region and the maximum
        surface slope against ``max_slope_deg``.

        Returns:
            NonPlanarAnalysis with stats and warnings
        """
        if self._analysis is not None:
            return self._analysis

        result = NonPlanarAnalysis()
        try:
            field = self.build_height_field()
        except ValueError as exc:
            result.warnings.append(str(exc))
            self._analysis = result
            return result

        valid = np.isfinite(field)
        result.coverage = float(valid.mean()) if field.size else 0.0
        result.z_top = self.z_top
        result.transition_z = self.transition_z

        if not valid.any():
            result.warnings.append("No surface coverage detected in height field")
            self._analysis = result
            return result

        # Height variation within the non-planar region
        z_t = self.transition_z
        region = valid & (field > z_t - self.layer_height)
        if region.any():
            result.max_amplitude = float(field[region].max() - field[region].min())

        # Maximum slope of the *raw* surface (what the nozzle would face)
        gy, gx = np.gradient(np.where(valid, field, np.nan), self.resolution)
        with np.errstate(invalid="ignore"):
            slope = np.degrees(np.arctan(np.hypot(gx, gy)))
        slope_valid = slope[np.isfinite(slope)]
        result.max_surface_slope_deg = (
            float(np.nanmax(slope_valid)) if slope_valid.size else 0.0
        )

        result.feasible = (
            result.coverage > 0.5 and result.max_amplitude > self.layer_height
        )
        if not result.feasible:
            result.warnings.append(
                "Top surface is too flat for non-planar slicing to help"
            )
        if result.max_surface_slope_deg > self.max_slope_deg:
            result.warnings.append(
                f"Surface slope {result.max_surface_slope_deg:.1f} deg exceeds "
                f"limit {self.max_slope_deg:.1f} deg; output is slope-limited"
            )

        self._analysis = result
        return result


def supports_nonplanar(
    vertices: np.ndarray,
    faces: Optional[np.ndarray],
    layer_height: float = 0.2,
    num_layers: int = 4,
) -> Tuple[bool, str]:
    """
    Convenience check: is the mesh suitable for non-planar top layers?

    Returns:
        (feasible, reason) tuple
    """
    try:
        slicer = NonPlanarSlicer(
            vertices, faces, layer_height=layer_height, num_layers=num_layers
        )
        analysis = slicer.analyze()
        reason = "; ".join(analysis.warnings) if analysis.warnings else "OK"
        return analysis.feasible, reason
    except Exception as exc:  # pragma: no cover - defensive
        logger.error(f"Non-planar analysis failed: {exc}")
        return False, str(exc)
