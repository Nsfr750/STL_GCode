"""
G-code optimization algorithms for the STL to GCode Converter.

This module provides various optimization techniques for G-code generation,
including path optimization, infill patterns, and print parameter tuning.
"""

import numpy as np
from typing import List, Dict, Tuple, Optional, Union, Iterator
import math
import random
import re
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

try:
    from scripts.language_manager import get_language_manager

    language_manager = get_language_manager()
except (ImportError, AttributeError):

    class _FallbackLanguageManager:
        """Minimal translator used when the language system is unavailable."""

        def translate(self, key: str, default: Optional[str] = None, **kwargs) -> str:
            template = default if default is not None else key
            try:
                return template.format(**kwargs) if kwargs else template
            except (KeyError, IndexError, ValueError):
                return template

    language_manager = _FallbackLanguageManager()


class GCodeOptimizer:
    """
    A class containing various G-code optimization algorithms.
    """

    @staticmethod
    def optimize_travel_path(
        points: List[Tuple[float, float, float]],
        current_pos: Tuple[float, float, float],
    ) -> List[Tuple[float, float, float]]:
        """
        Optimize the travel path using nearest-neighbor algorithm.

        Args:
            points: List of (x, y, z) points to visit
            current_pos: Current (x, y, z) position of the print head

        Returns:
            List of points in optimized order
        """
        if not points:
            return []

        points = points.copy()
        optimized_path = []
        current = np.array(current_pos)

        while points:
            # Find the nearest point to current position
            distances = [np.linalg.norm(current - np.array(p)) for p in points]
            nearest_idx = np.argmin(distances)
            nearest_point = points.pop(nearest_idx)

            # Add to optimized path and update current position
            optimized_path.append(nearest_point)
            current = np.array(nearest_point)

        return optimized_path

    @staticmethod
    def generate_infill_pattern(
        bounds: Tuple[float, float, float, float],
        angle: float = 45,
        spacing: float = 5.0,
    ) -> List[Tuple[float, float, float, float]]:
        """
        Generate an infill pattern with the specified angle and spacing.

        Args:
            bounds: (x_min, y_min, x_max, y_max) bounding box for infill
            angle: Angle of infill lines in degrees (0-180)
            spacing: Distance between infill lines

        Returns:
            List of (x1, y1, x2, y2) line segments
        """
        x_min, y_min, x_max, y_max = bounds
        width = x_max - x_min
        height = y_max - y_min

        # Convert angle to radians
        angle_rad = math.radians(angle)

        # Calculate the maximum distance we need to cover
        max_dim = math.sqrt(width**2 + height**2)

        # Generate lines perpendicular to the angle
        lines = []
        d = 0

        while d <= max_dim:
            # Calculate line endpoints
            if angle < 45 or angle > 135:
                # More horizontal lines
                x1 = x_min - height / math.tan(angle_rad)
                y1 = y_min
                x2 = x_min + height / math.tan(angle_rad)
                y2 = y_max

                # Offset the line
                x1 += d * math.cos(angle_rad)
                y1 += d * math.sin(angle_rad)
                x2 += d * math.cos(angle_rad)
                y2 += d * math.sin(angle_rad)
            else:
                # More vertical lines
                x1 = x_min
                y1 = y_min - width * math.tan(angle_rad)
                x2 = x_max
                y2 = y_min + width * math.tan(angle_rad)

                # Offset the line
                x1 += d * math.cos(angle_rad)
                y1 += d * math.sin(angle_rad)
                x2 += d * math.cos(angle_rad)
                y2 += d * math.sin(angle_rad)

            # Add line if it intersects the bounding box
            lines.append((x1, y1, x2, y2))
            d += spacing

        return lines

    @staticmethod
    def optimize_retraction(
        moves: List[Dict],
        retract_dist: float = 5.0,
        retract_speed: float = 40.0,
        min_travel: float = 1.0,
    ) -> List[Dict]:
        """
        Add retraction commands to the G-code moves where needed.

        Args:
            moves: List of move dictionaries with 'x', 'y', 'z', 'e', 'f' keys
            retract_dist: Distance to retract in mm
            retract_speed: Retraction speed in mm/s
            min_travel: Minimum travel distance to trigger retraction (mm)

        Returns:
            List of optimized moves with retractions
        """
        if not moves:
            return []

        optimized_moves = []
        extruded = False

        for i, move in enumerate(moves):
            # Check if this is a travel move (no extrusion)
            is_travel = "e" not in move or move.get("e", 0) <= 0

            if is_travel:
                # Calculate travel distance
                prev_move = moves[i - 1] if i > 0 else {"x": 0, "y": 0, "z": 0}
                dx = move.get("x", prev_move.get("x", 0)) - prev_move.get("x", 0)
                dy = move.get("y", prev_move.get("y", 0)) - prev_move.get("y", 0)
                travel_dist = math.sqrt(dx**2 + dy**2)

                # Add retraction if needed
                if travel_dist >= min_travel and extruded:
                    optimized_moves.append(
                        {
                            "command": "G1",
                            "e": -retract_dist,
                            "f": retract_speed * 60,  # Convert to mm/min
                            "comment": "Retract filament",
                        }
                    )
                    extruded = False
            else:
                # Add unretract if needed
                if not extruded:
                    optimized_moves.append(
                        {
                            "command": "G1",
                            "e": retract_dist,
                            "f": retract_speed * 60,  # Convert to mm/min
                            "comment": "Unretract filament",
                        }
                    )
                    extruded = True

            # Add the original move
            optimized_moves.append(move)

        return optimized_moves

    @staticmethod
    def calculate_optimal_speed(
        distance: float,
        max_speed: float,
        acceleration: float,
        corner_angle: Optional[float] = None,
    ) -> float:
        """
        Calculate the optimal speed for a move based on distance and cornering.

        Args:
            distance: Distance of the move in mm
            max_speed: Maximum speed in mm/s
            acceleration: Printer acceleration in mm/s²
            corner_angle: Angle between current and next move in degrees (optional)

        Returns:
            Optimal speed in mm/s
        """
        if distance <= 0:
            return 0

        # Calculate maximum speed based on acceleration and distance
        # v = sqrt(2 * a * d)
        max_possible_speed = math.sqrt(2 * acceleration * distance)

        # Reduce speed for sharp corners
        if corner_angle is not None:
            # Convert to radians and calculate speed factor (1.0 for 180°, 0.5 for 90°)
            angle_rad = math.radians(corner_angle)
            corner_factor = 0.5 * (1.0 + math.cos(angle_rad))
            max_possible_speed *= corner_factor

        # Don't exceed maximum speed
        return min(max_possible_speed, max_speed)

    @staticmethod
    def detect_arcs(points, tolerance=0.1, min_points=5):
        """
        Detect arcs in a sequence of 2D points and convert them to circular arcs.

        Args:
            points: List of (x, y) points
            tolerance: Maximum distance between original points and fitted arc
            min_points: Minimum number of points to consider for arc detection

        Returns:
            List of segments where each segment is either a line or an arc
            Each segment is a dict with keys: type, points, center, radius, start_angle, end_angle
        """
        if len(points) < 3:
            return [{"type": "line", "points": points}]

        segments = []
        segment_start = 0

        while segment_start < len(points) - 2:
            best_fit = None
            best_error = float("inf")
            best_end = segment_start + 2

            # Try to find the longest possible arc starting at segment_start
            for end in range(
                segment_start + min_points, min(segment_start + 100, len(points))
            ):
                arc_points = points[segment_start : end + 1]

                # Skip colinear points
                if GCodeOptimizer._are_colinear(arc_points):
                    continue

                # Fit circle to points
                center, radius, error = GCodeOptimizer._fit_circle(arc_points)

                # Check if this is a better fit
                if error < tolerance and error < best_error:
                    best_fit = {
                        "center": center,
                        "radius": radius,
                        "points": arc_points,
                    }
                    best_error = error
                    best_end = end

            if best_fit:
                # Calculate start and end angles
                start_vec = np.array(best_fit["points"][0]) - best_fit["center"]
                end_vec = np.array(best_fit["points"][-1]) - best_fit["center"]

                start_angle = np.arctan2(start_vec[1], start_vec[0])
                end_angle = np.arctan2(end_vec[1], end_vec[0])

                # Ensure angles are in the correct order
                if np.abs(end_angle - start_angle) > np.pi:
                    if end_angle > start_angle:
                        start_angle += 2 * np.pi
                    else:
                        end_angle += 2 * np.pi

                segments.append(
                    {
                        "type": "arc",
                        "center": best_fit["center"],
                        "radius": best_fit["radius"],
                        "start_angle": start_angle,
                        "end_angle": end_angle,
                        "points": best_fit["points"],
                    }
                )
                segment_start = best_end + 1
            else:
                # No good arc found, add as line segment
                end = min(segment_start + 10, len(points))
                segments.append({"type": "line", "points": points[segment_start:end]})
                segment_start = end

        return segments

    @staticmethod
    def _fit_circle(points):
        """Fit a circle to a set of 2D points using least squares."""
        points = np.array(points)
        x = points[:, 0]
        y = points[:, 1]

        # Formulate and solve the least squares problem
        A = np.column_stack((2 * x, 2 * y, np.ones_like(x)))
        b = x**2 + y**2
        c = np.linalg.lstsq(A, b, rcond=None)[0]

        # Extract circle parameters
        xc = c[0]
        yc = c[1]
        r = np.sqrt(c[2] + xc**2 + yc**2)

        # Calculate fitting error
        distances = np.sqrt((x - xc) ** 2 + (y - yc) ** 2)
        error = np.mean((distances - r) ** 2)

        return (xc, yc), r, error

    @staticmethod
    def _are_colinear(points, tolerance=1e-6):
        """Check if points are colinear within a given tolerance."""
        if len(points) < 3:
            return True

        x = np.array(points)[:, 0]
        y = np.array(points)[:, 1]

        # Fit a line to the points
        A = np.vstack([x, np.ones(len(x))]).T
        m, c = np.linalg.lstsq(A, y, rcond=None)[0]

        # Calculate distances from points to the line
        distances = np.abs(m * x - y + c) / np.sqrt(m**2 + 1)

        return np.max(distances) < tolerance

    @staticmethod
    def convert_arcs_to_gcode(segments, feedrate=1000, z_height=None):
        """
        Convert a list of segments (lines and arcs) to G-code.

        Args:
            segments: List of segments from detect_arcs()
            feedrate: Feedrate for G1 moves
            z_height: Optional Z height for 3D moves

        Returns:
            List of G-code commands as strings
        """
        gcode = []
        current_pos = None

        for segment in segments:
            if segment["type"] == "line":
                for point in segment["points"]:
                    x, y = point
                    cmd = f"G1 X{x:.3f} Y{y:.3f}"
                    if z_height is not None:
                        cmd += f" Z{z_height:.3f}"
                    cmd += f" F{feedrate}"
                    gcode.append(cmd)
                    current_pos = (x, y, z_height) if z_height is not None else (x, y)

            elif segment["type"] == "arc":
                # Convert arc to G2/G3 command
                x_start, y_start = segment["points"][0]
                x_end, y_end = segment["points"][-1]
                cx, cy = segment["center"]

                # Determine direction (G2 = CW, G3 = CCW)
                cross = (x_start - cx) * (y_end - cy) - (y_start - cy) * (x_end - cx)
                cmd = "G2" if cross < 0 else "G3"

                # Calculate I and J offsets
                i = cx - x_start
                j = cy - y_start

                # Format G-code command
                gcode_cmd = (
                    f"{cmd} X{x_end:.3f} Y{y_end:.3f} I{i:.3f} J{j:.3f} F{feedrate}"
                )
                if z_height is not None:
                    gcode_cmd = f"G1 Z{z_height:.3f} F{feedrate/2}\n" + gcode_cmd

                gcode.append(gcode_cmd)
                current_pos = (
                    (x_end, y_end, z_height) if z_height is not None else (x_end, y_end)
                )

        return gcode

    @staticmethod
    def remove_redundant_moves(gcode_commands, tolerance=0.001):
        """
        Remove redundant G-code moves that don't change the tool position.

        Args:
            gcode_commands: List of G-code command strings
            tolerance: Minimum distance to consider a move non-redundant

        Returns:
            List of optimized G-code commands
        """
        if not gcode_commands:
            return []

        optimized = []
        last_pos = {"X": 0, "Y": 0, "Z": 0, "E": 0, "F": 0}

        for cmd in gcode_commands:
            # Skip comments and empty lines
            cmd = cmd.strip()
            if not cmd or cmd.startswith(";"):
                optimized.append(cmd)
                continue

            # Parse the command
            parts = cmd.split(";")[0].split()  # Remove comments and split
            if not parts:
                continue

            cmd_type = parts[0]

            # Only process G1 (linear move) and G0 (rapid move) commands
            if cmd_type not in ("G0", "G1"):
                optimized.append(cmd)
                continue

            # Parse coordinates and parameters
            current_pos = last_pos.copy()
            has_movement = False

            for part in parts[1:]:
                if not part:
                    continue
                axis = part[0].upper()
                if axis in current_pos:
                    try:
                        value = float(part[1:])
                        current_pos[axis] = value
                        has_movement = True
                    except (ValueError, IndexError):
                        pass

            # Check if the move is redundant
            if has_movement:
                # Calculate movement distance
                distance_sq = 0
                for axis in "XYZE":
                    if axis in current_pos and axis in last_pos:
                        delta = current_pos[axis] - last_pos[axis]
                        distance_sq += delta * delta

                if distance_sq >= tolerance * tolerance:
                    # Non-redundant move, keep it
                    optimized.append(cmd)
                    last_pos = current_pos
            else:
                # No movement, but might have other parameters (like feedrate)
                if "F" in current_pos and current_pos["F"] != last_pos["F"]:
                    optimized.append(f"G1 F{current_pos['F']:.1f}")
                    last_pos["F"] = current_pos["F"]

        return optimized

    @staticmethod
    def smooth_extrusion(gcode_commands, window_size=5, max_deviation=0.05):
        """
        Smooth extrusion values to reduce sudden changes in flow rate.

        Args:
            gcode_commands: List of G-code command strings
            window_size: Number of points to consider for smoothing
            max_deviation: Maximum allowed deviation from original extrusion

        Returns:
            List of G-code commands with smoothed extrusion
        """
        if not gcode_commands:
            return []

        # First pass: extract all extrusion values and their positions
        extrusions = []
        for i, cmd in enumerate(gcode_commands):
            cmd = cmd.strip()
            if not cmd or cmd.startswith(";"):
                continue

            parts = cmd.split(";")[0].split()
            if not parts or parts[0] not in ("G0", "G1"):
                continue

            for part in parts[1:]:
                if part.upper().startswith("E"):
                    try:
                        e_value = float(part[1:])
                        extrusions.append((i, e_value))
                    except (ValueError, IndexError):
                        pass
                    break

        if len(extrusions) < 3:  # Not enough points to smooth
            return gcode_commands

        # Apply moving average smoothing to extrusion values
        smoothed_extrusions = extrusions.copy()
        half_window = window_size // 2

        for i in range(len(extrusions)):
            start = max(0, i - half_window)
            end = min(len(extrusions), i + half_window + 1)
            window = extrusions[start:end]

            # Calculate average of the window
            avg = sum(e for _, e in window) / len(window)

            # Limit the change to max_deviation
            original_e = extrusions[i][1]
            if abs(avg - original_e) > max_deviation:
                if avg > original_e:
                    smoothed_e = original_e + max_deviation
                else:
                    smoothed_e = original_e - max_deviation
            else:
                smoothed_e = avg

            smoothed_extrusions[i] = (extrusions[i][0], smoothed_e)

        # Second pass: update the G-code with smoothed extrusion values
        result = gcode_commands.copy()
        for idx, e_value in smoothed_extrusions:
            cmd = result[idx].strip()
            if not cmd or cmd.startswith(";"):
                continue

            # Replace the extrusion value
            parts = cmd.split(";")
            gcode_parts = parts[0].split()

            # Find and update the E parameter
            for i, part in enumerate(gcode_parts[1:], 1):
                if part.upper().startswith("E"):
                    gcode_parts[i] = f"E{e_value:.5f}".rstrip("0").rstrip(".")
                    break

            # Reconstruct the command
            result[idx] = " ".join(gcode_parts)
            if len(parts) > 1:  # Add back the comment if it existed
                result[idx] += " ;" + ";".join(parts[1:])

        return result

    @staticmethod
    def simplify_path(
        points: List[Tuple[float, ...]], tolerance: float = 0.05
    ) -> List[Tuple[float, ...]]:
        """
        Simplify a polyline using the Ramer-Douglas-Peucker algorithm.

        Reduces the number of points in a toolpath while keeping the deviation
        from the original path below ``tolerance``. Works in any dimension.

        Args:
            points: List of points (tuples/lists of equal length, 2D or 3D)
            tolerance: Maximum allowed deviation from the original path (mm)

        Returns:
            Simplified list of points, preserving the first and last points
        """
        if len(points) < 3 or tolerance <= 0:
            return [tuple(p) for p in points]

        pts = np.asarray(points, dtype=float)
        keep = np.zeros(len(pts), dtype=bool)
        keep[0] = keep[-1] = True

        stack = [(0, len(pts) - 1)]
        while stack:
            start, end = stack.pop()
            if end <= start + 1:
                continue

            a = pts[start]
            b = pts[end]
            ab = b - a
            ab_len = float(np.linalg.norm(ab))
            segment = pts[start : end + 1] - a

            if ab_len < 1e-12:
                distances = np.linalg.norm(segment, axis=1)
            else:
                # Perpendicular distance to the infinite line through a->b
                n = ab / ab_len
                proj = np.outer(segment @ n, n)
                distances = np.linalg.norm(segment - proj, axis=1)

            idx = int(np.argmax(distances))
            if distances[idx] > tolerance:
                keep[start + idx] = True
                stack.append((start, start + idx))
                stack.append((start + idx, end))

        return [tuple(p) for p in pts[keep]]

    @staticmethod
    def optimize_travel_path_2opt(
        points: List[Tuple[float, float, float]],
        current_pos: Tuple[float, float, float],
        max_iterations: int = 100,
    ) -> List[Tuple[float, float, float]]:
        """
        Optimize travel ordering with nearest-neighbor seeding followed by
        2-opt improvement (open-path travelling salesman).

        Args:
            points: List of (x, y, z) points to visit
            current_pos: Current (x, y, z) position of the print head
            max_iterations: Maximum 2-opt improvement rounds

        Returns:
            List of points in optimized visit order
        """
        if len(points) < 4:
            return GCodeOptimizer.optimize_travel_path(points, current_pos)

        path = GCodeOptimizer.optimize_travel_path(points, current_pos)
        # Index 0 is the fixed start position, indices 1..N are the visit order
        arr = [np.asarray(current_pos, dtype=float)] + [
            np.asarray(p, dtype=float) for p in path
        ]

        def dist(a: np.ndarray, b: np.ndarray) -> float:
            return float(np.linalg.norm(a - b))

        improved = True
        iterations = 0
        n = len(arr)

        while improved and iterations < max_iterations:
            improved = False
            iterations += 1
            for i in range(1, n - 1):
                for j in range(i + 1, n):
                    d0 = dist(arr[i - 1], arr[i])
                    d1 = dist(arr[i - 1], arr[j])
                    if j + 1 < n:
                        d0 += dist(arr[j], arr[j + 1])
                        d1 += dist(arr[i], arr[j + 1])
                    if d1 < d0 - 1e-9:
                        arr[i : j + 1] = arr[i : j + 1][::-1]
                        improved = True

        return [tuple(p) for p in arr[1:]]

    @staticmethod
    def _parse_move_params(cmd: str) -> Dict[str, float]:
        """Parse letter-prefixed parameters from a G-code command."""
        params: Dict[str, float] = {}
        parts = cmd.split(";")[0].split()
        for part in parts[1:]:
            if len(part) < 2:
                continue
            axis = part[0].upper()
            try:
                params[axis] = float(part[1:])
            except ValueError:
                continue
        return params

    @staticmethod
    def merge_collinear_moves(
        gcode_commands: List[str], angle_tolerance_deg: float = 0.5
    ) -> List[str]:
        """
        Merge consecutive collinear G0/G1 moves into a single move.

        When consecutive moves travel in (nearly) the same direction the
        intermediate waypoints are redundant; removing them shortens the
        file and avoids micro-pauses. Extrusion moves are only merged in
        absolute-extrusion mode (the endpoint E value is kept), travel
        moves are always safe to merge.

        Args:
            gcode_commands: List of G-code command strings
            angle_tolerance_deg: Maximum angle between move directions to
                still consider them collinear (degrees)

        Returns:
            Optimized list of G-code commands
        """
        if not gcode_commands:
            return []

        cos_tol = math.cos(math.radians(angle_tolerance_deg))
        result = list(gcode_commands)
        merged = 0

        # Collect indices of G0/G1 commands with their parsed params
        moves = []
        for idx, raw in enumerate(result):
            stripped = raw.strip()
            if not stripped or stripped.startswith(";"):
                continue
            parts = stripped.split(";")[0].split()
            if parts and parts[0] in ("G0", "G1"):
                moves.append((idx, GCodeOptimizer._parse_move_params(stripped)))

        drop = set()
        cur_pos = {"X": 0.0, "Y": 0.0, "Z": 0.0, "E": 0.0}
        prev_vec: Optional[np.ndarray] = None
        prev_idx: Optional[int] = None
        prev_e_rate: Optional[float] = None
        prev_f: Optional[float] = None

        for idx, params in moves:
            vec = np.array(
                [
                    params.get("X", cur_pos["X"]) - cur_pos["X"],
                    params.get("Y", cur_pos["Y"]) - cur_pos["Y"],
                    params.get("Z", cur_pos["Z"]) - cur_pos["Z"],
                ]
            )
            length = float(np.linalg.norm(vec))
            e_delta = params.get("E", cur_pos["E"]) - cur_pos["E"]
            has_e = "E" in params and e_delta > 0.0
            e_rate = e_delta / length if has_e and length > 1e-9 else None

            mergeable = (
                length > 1e-9
                and prev_vec is not None
                and prev_idx is not None
                # Same move kind: both extruding at a similar rate, or both
                # travel moves
                and (e_rate is None) == (prev_e_rate is None)
                and (
                    e_rate is None
                    or prev_e_rate is None
                    or abs(e_rate - prev_e_rate) <= 0.05 * max(e_rate, prev_e_rate)
                )
                # Same feedrate (or not re-specified)
                and (
                    "F" not in params
                    or prev_f is None
                    or abs(params["F"] - prev_f) < 1e-6
                )
            )

            if mergeable:
                cos_angle = float(
                    np.dot(prev_vec, vec) / (np.linalg.norm(prev_vec) * length)
                )
                mergeable = cos_angle >= cos_tol

            if mergeable:
                # Drop the earlier member of the run; the current command
                # already encodes the furthest target point, so keeping it
                # merges the whole run into one move.
                drop.add(prev_idx)
                merged += 1
                prev_idx = idx
            elif length > 1e-9:
                prev_vec = vec
                prev_idx = idx
                prev_e_rate = e_rate
            else:
                prev_vec = None
                prev_idx = None
                prev_e_rate = None

            if "F" in params:
                prev_f = params["F"]
            cur_pos = {
                "X": params.get("X", cur_pos["X"]),
                "Y": params.get("Y", cur_pos["Y"]),
                "Z": params.get("Z", cur_pos["Z"]),
                "E": params.get("E", cur_pos["E"]),
            }

        if merged:
            logger.debug(f"Merged {merged} collinear moves")
        return [cmd for idx, cmd in enumerate(result) if idx not in drop]

    @staticmethod
    def fit_arcs_in_gcode(
        gcode_commands: List[str], tolerance: float = 0.1, min_points: int = 8
    ) -> List[str]:
        """
        Detect circular arcs in consecutive planar G1 moves and replace them
        with G2/G3 arc commands, reducing file size and stutter on curves.

        Runs of coplanar (constant Z) extrusion or travel moves are grouped
        into polylines, arc-fitted, and re-emitted. Non-planar runs and all
        other commands pass through unchanged.

        Args:
            gcode_commands: List of G-code command strings
            tolerance: Maximum deviation allowed between the fitted arc and
                the original points (mm)
            min_points: Minimum polyline length to consider for arc fitting

        Returns:
            List of G-code commands with detected arcs as G2/G3
        """
        if not gcode_commands:
            return []

        result: List[str] = []
        run: List[Tuple[int, Dict[str, float]]] = []  # (index, params)
        cur_pos = {"X": 0.0, "Y": 0.0, "Z": 0.0}

        def flush_run() -> None:
            nonlocal run
            if len(run) < min_points:
                for idx, _ in run:
                    result.append(gcode_commands[idx])
                run = []
                return

            points = [(p["X"], p["Y"]) for _, p in run]
            segments = GCodeOptimizer.detect_arcs(
                points, tolerance=tolerance, min_points=min_points
            )
            feedrate = run[-1][1].get("F", run[0][1].get("F", 0.0))
            point_cursor = 0

            for segment in segments:
                count = len(segment["points"])
                if count <= 0:
                    continue

                if segment["type"] == "line":
                    for _ in range(count):
                        result.append(gcode_commands[run[point_cursor][0]])
                        point_cursor += 1
                    continue

                # Arc segment: the first covered point is the arc start, so
                # emit the original move that lands the head on it, then
                # replace the remaining moves with a single G2/G3 command.
                result.append(gcode_commands[run[point_cursor][0]])
                s = point_cursor
                e = point_cursor + count - 1
                x_start, y_start = points[s]
                x_end, y_end = points[e]
                cx, cy = segment["center"]

                cross = (x_start - cx) * (y_end - cy) - (y_start - cy) * (x_end - cx)
                cmd = "G2" if cross < 0 else "G3"
                arc_cmd = (
                    f"{cmd} X{x_end:.3f} Y{y_end:.3f} "
                    f"I{cx - x_start:.3f} J{cy - y_start:.3f}"
                )

                last_params = run[e][1]
                if "E" in last_params:
                    arc_cmd += f" E{last_params['E']:.5f}".rstrip("0").rstrip(".")
                if "F" in last_params:
                    arc_cmd += f" F{last_params['F']:.0f}"
                elif feedrate:
                    arc_cmd += f" F{feedrate:.0f}"
                result.append(arc_cmd + " ; fitted arc")
                point_cursor += count

            # Emit any trailing points not covered by segments
            while point_cursor < len(run):
                result.append(gcode_commands[run[point_cursor][0]])
                point_cursor += 1
            run = []

        for idx, raw in enumerate(gcode_commands):
            stripped = raw.strip()
            parts = stripped.split(";")[0].split() if stripped else []

            if parts and parts[0] == "G1":
                params = GCodeOptimizer._parse_move_params(stripped)
                new_x = params.get("X", cur_pos["X"])
                new_y = params.get("Y", cur_pos["Y"])
                new_z = params.get("Z", cur_pos["Z"])

                if "Z" in params and abs(new_z - cur_pos["Z"]) > 1e-9:
                    # Z change inside a run breaks coplanarity
                    flush_run()
                    result.append(raw)
                else:
                    params["X"], params["Y"], params["Z"] = new_x, new_y, new_z
                    run.append((idx, params))
                cur_pos = {"X": new_x, "Y": new_y, "Z": new_z}
            else:
                flush_run()
                result.append(raw)

        flush_run()
        return result

    @staticmethod
    def calculate_adaptive_layer_heights(
        vertices: np.ndarray,
        faces: Optional[np.ndarray] = None,
        min_layer: float = 0.05,
        max_layer: float = 0.3,
        base_layer: float = 0.2,
    ) -> List[float]:
        """
        Compute adaptive layer heights from the mesh surface slopes.

        Shallow (near-horizontal) surfaces get thin layers to reduce
        stair-stepping, steep (near-vertical) walls get thick layers for
        faster printing. Faces without face data fall back to vertex-slope
        estimation.

        Args:
            vertices: (N, 3) array of mesh vertices
            faces: Optional (M, 3) array of triangle indices
            min_layer: Minimum allowed layer height (mm)
            max_layer: Maximum allowed layer height (mm)
            base_layer: Nominal layer height used when the slope is average (mm)

        Returns:
            List of Z coordinates for each layer boundary
        """
        vertices = np.asarray(vertices, dtype=float)
        if len(vertices) == 0:
            return []

        z_min = float(vertices[:, 2].min())
        z_max = float(vertices[:, 2].max())
        if z_max <= z_min:
            return [z_min]

        if faces is not None and len(faces) > 0:
            tris = vertices[np.asarray(faces)]
            normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
            norms = np.linalg.norm(normals, axis=1)
            norms[norms < 1e-12] = 1.0
            nz = np.abs(normals[:, 2]) / norms
            tri_z_lo = tris[:, :, 2].min(axis=1)
            tri_z_hi = tris[:, :, 2].max(axis=1)
        else:
            # Fallback: estimate local slope from vertex distribution
            nz = np.full(len(vertices), 0.5)
            tri_z_lo = tri_z_hi = vertices[:, 2]

        # A face influences every height band its Z range spans, not just
        # its centroid: tall walls mark all bands they cross
        bin_size = max(min_layer / 4.0, 0.01)
        n_bins = max(1, int(math.ceil((z_max - z_min) / bin_size)) + 1)
        bin_min_nz = np.ones(n_bins)  # 1.0 = horizontal surface

        for lo, hi, c in zip(tri_z_lo, tri_z_hi, nz):
            b0 = max(0, int((lo - z_min) / bin_size))
            b1 = min(n_bins - 1, int(math.ceil((hi - z_min) / bin_size)))
            bin_min_nz[b0 : b1 + 1] = np.minimum(bin_min_nz[b0 : b1 + 1], c)

        # Walk upward choosing a layer height per position: steeper walls
        # (nz near 0) allow thicker layers, flatter regions force thin ones.
        heights = [z_min]
        z = z_min
        while z < z_max:
            b = min(int((z - z_min) / bin_size), n_bins - 1)
            steepness = 1.0 - bin_min_nz[b]  # 0=flat surface, 1=vertical wall
            h = min_layer + (max_layer - min_layer) * steepness
            h = min(max(h, min_layer), max_layer)
            # Don't overshoot the model top
            z = min(z + h, z_max)
            heights.append(z)

        return heights

    @staticmethod
    def limit_volumetric_flow(
        gcode_commands: List[str],
        max_volumetric_speed: float,
        filament_diameter: float = 1.75,
    ) -> List[str]:
        """
        Cap feedrates so the extruded volumetric flow stays below the hotend
        limit (mm^3/s). Moves without extrusion are unchanged.

        Args:
            gcode_commands: List of G-code command strings
            max_volumetric_speed: Maximum hotend flow rate in mm^3/s
            filament_diameter: Filament diameter in mm

        Returns:
            List of G-code commands with limited feedrates
        """
        if not gcode_commands or max_volumetric_speed <= 0:
            return list(gcode_commands)

        filament_area = math.pi * (filament_diameter / 2.0) ** 2
        result: List[str] = []
        last_pos = {"X": 0.0, "Y": 0.0, "Z": 0.0, "E": 0.0}

        for raw in gcode_commands:
            stripped = raw.strip()
            parts = stripped.split(";")[0].split() if stripped else []

            if parts and parts[0] in ("G0", "G1"):
                params = GCodeOptimizer._parse_move_params(stripped)
                e_val = params.get("E", 0.0)
                dx = params.get("X", last_pos["X"]) - last_pos["X"]
                dy = params.get("Y", last_pos["Y"]) - last_pos["Y"]
                dz = params.get("Z", last_pos["Z"]) - last_pos["Z"]
                dist = math.sqrt(dx * dx + dy * dy + dz * dz)

                if e_val > 0 and dist > 1e-9 and "F" in params:
                    feed_mm_s = params["F"] / 60.0
                    # mm^3 extruded per mm of travel * mm/s = mm^3/s
                    flow = e_val * filament_area / dist * feed_mm_s
                    if flow > max_volumetric_speed:
                        limited = max_volumetric_speed * dist / (e_val * filament_area)
                        params["F"] = limited * 60.0
                        # Rebuild the command with the limited feedrate
                        prefix = parts[0]
                        comment = ""
                        if ";" in raw:
                            comment = " ;" + raw.split(";", 1)[1]
                        tokens = [prefix]
                        for k in ("X", "Y", "Z", "E", "F"):
                            if k in params:
                                tokens.append(
                                    f"{k}{params[k]:.5f}".rstrip("0").rstrip(".")
                                )
                        raw = " ".join(tokens) + comment
                        stripped = raw.strip()

                last_pos.update(
                    {
                        "X": params.get("X", last_pos["X"]),
                        "Y": params.get("Y", last_pos["Y"]),
                        "Z": params.get("Z", last_pos["Z"]),
                    }
                )
                if "E" in params:
                    last_pos["E"] = params["E"]
            elif (
                parts
                and parts[0] == "G92"
                and any(p.upper().startswith("E") for p in parts[1:])
            ):
                last_pos["E"] = GCodeOptimizer._parse_move_params(stripped).get(
                    "E", 0.0
                )

            result.append(raw)

        return result

    @staticmethod
    def optimize_seam_position(
        perimeter: List[Tuple[float, float]],
        strategy: str = "nearest",
        reference_point: Optional[Tuple[float, float]] = None,
        seed: Optional[int] = None,
    ) -> List[Tuple[float, float]]:
        """
        Rotate a closed perimeter polyline so the seam (start point) lands in
        the desired location.

        Args:
            perimeter: Closed loop of (x, y) points (last == first or implied)
            strategy: One of 'nearest' (closest to reference/previous pos),
                'rear' (maximum Y), 'sharpest_corner' (deepest concave corner),
                'random'
            reference_point: (x, y) used by the 'nearest' strategy
            seed: Optional RNG seed for 'random'

        Returns:
            Rotated list of perimeter points
        """
        if len(perimeter) < 3:
            return list(perimeter)

        pts = np.asarray(perimeter, dtype=float)
        # Drop duplicated closing point if present
        if np.allclose(pts[0], pts[-1]):
            pts = pts[:-1]
        n = len(pts)

        if strategy == "random":
            rng = random.Random(seed)
            start = rng.randrange(n)
        elif strategy == "rear":
            start = int(np.argmax(pts[:, 1]))
        elif strategy == "sharpest_corner":
            # Find the most concave corner: smallest signed turn angle
            prev = np.roll(pts, 1, axis=0)
            nxt = np.roll(pts, -1, axis=0)
            v_in = pts - prev
            v_out = nxt - pts
            cross = v_in[:, 0] * v_out[:, 1] - v_in[:, 1] * v_out[:, 0]
            norms = np.linalg.norm(v_in, axis=1) * np.linalg.norm(v_out, axis=1)
            norms[norms < 1e-12] = 1.0
            # Negative cross product (CW) with big magnitude = sharp corner
            score = cross / norms
            start = int(np.argmin(score))
        else:  # 'nearest'
            ref = np.asarray(reference_point) if reference_point is not None else pts[0]
            start = int(np.argmin(np.linalg.norm(pts - ref, axis=1)))

        rotated = np.vstack([pts[start:], pts[:start], pts[start : start + 1]])
        return [tuple(p) for p in rotated]

    @staticmethod
    def apply_coasting_wipe(
        moves: List[Dict],
        coast_distance: float = 0.2,
        wipe_distance: float = 1.0,
        min_segment: float = 0.5,
    ) -> List[Dict]:
        """
        Apply coasting (stop extruding slightly before the end of a path) and
        wipe (short re-trace during the start of travel) to reduce stringing
        and blobs at path ends.

        Args:
            moves: List of move dicts with 'x', 'y', optional 'z', 'e', 'f'
            coast_distance: Distance at path end to travel without extruding (mm)
            wipe_distance: Distance to retrace during the following travel (mm)
            min_segment: Minimum move length to apply coasting (mm)

        Returns:
            New list of move dicts with coasting/wipe applied
        """
        if not moves or coast_distance <= 0:
            return list(moves)

        result: List[Dict] = []
        for i, move in enumerate(moves):
            is_extrusion = move.get("e", 0) > 0 and "x" in move and "y" in move
            next_is_travel = i + 1 < len(moves) and moves[i + 1].get("e", 0) <= 0

            if is_extrusion and next_is_travel:
                prev = result[-1] if result else {"x": 0.0, "y": 0.0}
                dx = move["x"] - prev.get("x", 0.0)
                dy = move["y"] - prev.get("y", 0.0)
                seg_len = math.hypot(dx, dy)

                if seg_len >= min_segment:
                    # Split the move: extrude up to len - coast, coast the rest
                    split = max(seg_len - coast_distance, 0.0) / seg_len
                    extrude_move = dict(move)
                    extrude_move["x"] = prev.get("x", 0.0) + dx * split
                    extrude_move["y"] = prev.get("y", 0.0) + dy * split
                    extrude_move["e"] = move["e"] * split
                    result.append(extrude_move)
                    # Coast portion: same target, no extrusion
                    coast_move = {"x": move["x"], "y": move["y"], "f": move.get("f")}
                    result.append(coast_move)
                    continue

            result.append(dict(move))

        return result

    @staticmethod
    def generate_gyroid_infill(
        bounds: Tuple[float, float, float, float],
        wavelength: float = 4.0,
        resolution: float = 0.5,
        z_height: float = 0.0,
    ) -> List[Tuple[float, float, float, float]]:
        """
        Generate a gyroid infill pattern by marching-squares extraction of
        the zero level set of sin(x)cos(y) + sin(y)cos(z) + sin(z)cos(x).

        Gyroid infill is a continuous, nearly-isotropic pattern with good
        strength-to-weight ratio and no self-intersections.

        Args:
            bounds: (x_min, y_min, x_max, y_max) region to fill
            wavelength: Gyroid cell size in mm
            resolution: Grid sampling step in mm (smaller = smoother curves)
            z_height: Current layer Z, used to modulate the pattern per layer

        Returns:
            List of (x1, y1, x2, y2) infill line segments
        """
        x_min, y_min, x_max, y_max = bounds
        if x_max <= x_min or y_max <= y_min or wavelength <= 0 or resolution <= 0:
            return []

        k = 2.0 * math.pi / wavelength
        xs = np.arange(x_min, x_max + resolution, resolution)
        ys = np.arange(y_min, y_max + resolution, resolution)
        X, Y = np.meshgrid(xs * k, ys * k, indexing="ij")
        F = (
            np.sin(X) * np.cos(Y)
            + np.sin(Y) * np.cos(z_height * k)
            + np.sin(z_height * k) * np.cos(X)
        )

        segments: List[Tuple[float, float, float, float]] = []
        ni, nj = F.shape

        def edge_point(i0, j0, i1, j1):
            """Linear-interpolated zero crossing on a grid edge."""
            f0, f1 = F[i0, j0], F[i1, j1]
            t = 0.5 if f1 == f0 else f0 / (f0 - f1)
            x = xs[i0] + (xs[i1] - xs[i0]) * t
            y = ys[j0] + (ys[j1] - ys[j0]) * t
            return (x, y)

        for i in range(ni - 1):
            for j in range(nj - 1):
                corners = [F[i, j], F[i + 1, j], F[i + 1, j + 1], F[i, j + 1]]
                code = sum(1 << c for c, v in enumerate(corners) if v > 0)
                if code in (0, 15):
                    continue

                # Edge midpoints in CCW order: bottom, right, top, left
                edges = []
                if (corners[0] > 0) != (corners[1] > 0):
                    edges.append(edge_point(i, j, i + 1, j))
                if (corners[1] > 0) != (corners[2] > 0):
                    edges.append(edge_point(i + 1, j, i + 1, j + 1))
                if (corners[2] > 0) != (corners[3] > 0):
                    edges.append(edge_point(i, j + 1, i + 1, j + 1))
                if (corners[3] > 0) != (corners[0] > 0):
                    edges.append(edge_point(i, j, i, j + 1))

                if len(edges) == 2:
                    segments.append(
                        (edges[0][0], edges[0][1], edges[1][0], edges[1][1])
                    )
                elif len(edges) == 4:
                    # Ambiguous saddle: resolve by cell-center field value
                    center_f = sum(corners) / 4.0
                    if center_f > 0:
                        segments.append(
                            (edges[0][0], edges[0][1], edges[3][0], edges[3][1])
                        )
                        segments.append(
                            (edges[1][0], edges[1][1], edges[2][0], edges[2][1])
                        )
                    else:
                        segments.append(
                            (edges[0][0], edges[0][1], edges[1][0], edges[1][1])
                        )
                        segments.append(
                            (edges[2][0], edges[2][1], edges[3][0], edges[3][1])
                        )

        return segments

    @staticmethod
    def junction_deviation_speed(
        junction_deviation: float, acceleration: float, junction_angle_deg: float
    ) -> float:
        """
        Maximum cornering speed using Marlin-style junction deviation.

        Computes the highest speed at which a direction change of
        ``junction_angle_deg`` can be taken without exceeding the allowed
        centripetal deviation.

        Args:
            junction_deviation: Allowed deviation distance (mm)
            acceleration: X/Y acceleration limit (mm/s^2)
            junction_angle_deg: Angle between incoming and outgoing moves
                in degrees (0 = straight, 180 = full reversal)

        Returns:
            Maximum allowed junction speed in mm/s
        """
        if junction_angle_deg <= 1e-9 or acceleration <= 0:
            return float("inf")
        # Marlin junction deviation: v² = jd·a·sin(θ'/2) / (1 - sin(θ'/2))
        # where θ' is the interior junction angle (θ' = 180° - direction
        # change). With θ = direction change, sin(θ'/2) = cos(θ/2).
        cos_half = math.cos(math.radians(min(junction_angle_deg, 180.0) / 2.0))
        denom = 1.0 - cos_half
        if denom <= 1e-9:
            return float("inf")
        return math.sqrt(junction_deviation * acceleration * cos_half / denom)

    @staticmethod
    def optimize_gcode(gcode_commands, optimize_level=2, options=None):
        """
        Apply multiple optimization passes to G-code.

        Args:
            gcode_commands: List of G-code command strings
            optimize_level: Optimization level (0=none, 1=basic, 2=aggressive)
            options: Optional dict of pass-specific settings:
                - remove_redundant_moves (bool, default True)
                - combine_coincident_moves (bool, default True): merge
                  collinear moves
                - collinear_angle_tolerance (float, degrees, default 0.5)
                - smooth_extrusion (bool, default True)
                - enable_arc_detection (bool, default True): fit G2/G3 arcs
                - arc_tolerance (float, mm, default 0.1)
                - min_arc_points (int, default 8)
                - max_volumetric_speed (float, mm^3/s, default 0 = disabled)
                - filament_diameter (float, mm, default 1.75)

        Returns:
            Optimized list of G-code commands
        """
        if not gcode_commands:
            return []

        options = options or {}
        optimized = list(gcode_commands)

        if options.get("remove_redundant_moves", True):
            optimized = GCodeOptimizer.remove_redundant_moves(optimized)

        if optimize_level >= 1:
            if options.get("combine_coincident_moves", True):
                optimized = GCodeOptimizer.merge_collinear_moves(
                    optimized,
                    angle_tolerance_deg=options.get("collinear_angle_tolerance", 0.5),
                )

            if options.get("smooth_extrusion", True):
                optimized = GCodeOptimizer.smooth_extrusion(optimized)

            # Remove empty lines and trailing whitespace
            optimized = [line.rstrip() for line in optimized if line.strip()]

        if optimize_level >= 2:
            if options.get("enable_arc_detection", True):
                optimized = GCodeOptimizer.fit_arcs_in_gcode(
                    optimized,
                    tolerance=options.get("arc_tolerance", 0.1),
                    min_points=options.get("min_arc_points", 8),
                )

            max_vol = options.get("max_volumetric_speed", 0)
            if max_vol and max_vol > 0:
                optimized = GCodeOptimizer.limit_volumetric_flow(
                    optimized,
                    max_volumetric_speed=max_vol,
                    filament_diameter=options.get("filament_diameter", 1.75),
                )

        return optimized

    @staticmethod
    def _heuristic(a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """Calculate the Manhattan distance between two points."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    @staticmethod
    def _get_neighbors(
        grid: List[List[int]], pos: Tuple[int, int]
    ) -> List[Tuple[int, int]]:
        """Get valid neighbors for a position in the grid."""
        rows, cols = len(grid), len(grid[0])
        x, y = pos
        neighbors = [
            (x + dx, y + dy)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            if 0 <= x + dx < rows and 0 <= y + dy < cols and grid[x + dx][y + dy] == 0
        ]
        return neighbors

    @staticmethod
    def astar_path(
        grid: List[List[int]], start: Tuple[int, int], end: Tuple[int, int]
    ) -> List[Tuple[int, int]]:
        """
        A* pathfinding algorithm to find the shortest path in a grid.

        Args:
            grid: 2D grid where 0 is walkable and 1 is an obstacle
            start: Starting position (row, col)
            end: Target position (row, col)

        Returns:
            List of positions from start to end (inclusive)
        """
        import heapq

        # Priority queue: (f_score, count, position, path)
        count = 0
        open_set = [(0, count, start, [start])]
        heapq.heapify(open_set)

        # Track visited nodes and their g_scores
        g_scores = {start: 0}
        f_scores = {start: GCodeOptimizer._heuristic(start, end)}

        open_set_hash = {start}

        while open_set:
            _, _, current, path = heapq.heappop(open_set)
            open_set_hash.remove(current)

            if current == end:
                return path

            for neighbor in GCodeOptimizer._get_neighbors(grid, current):
                # Tentative g_score
                tentative_g_score = g_scores[current] + 1

                if neighbor not in g_scores or tentative_g_score < g_scores[neighbor]:
                    g_scores[neighbor] = tentative_g_score
                    f_score = tentative_g_score + GCodeOptimizer._heuristic(
                        neighbor, end
                    )

                    if neighbor not in open_set_hash:
                        count += 1
                        new_path = path + [neighbor]
                        heapq.heappush(open_set, (f_score, count, neighbor, new_path))
                        open_set_hash.add(neighbor)
                        f_scores[neighbor] = f_score

        return []  # No path found

    @staticmethod
    def _raster_to_world(
        grid_pos: Tuple[int, int],
        cell_size: float,
        bounds: Tuple[float, float, float, float],
    ) -> Tuple[float, float]:
        """Convert grid coordinates to world coordinates."""
        x_min, y_min, _, _ = bounds
        return (x_min + grid_pos[1] * cell_size, y_min + grid_pos[0] * cell_size)

    @staticmethod
    def generate_optimized_infill(
        bounds: Tuple[float, float, float, float],
        angle: float = 45,
        spacing: float = 5.0,
        resolution: float = 1.0,
    ) -> List[Tuple[float, float, float, float]]:
        """
        Generate optimized infill pattern using A* path planning.

        Args:
            bounds: (x_min, y_min, x_max, y_max) bounding box for infill
            angle: Angle of infill lines in degrees (0-180)
            spacing: Distance between infill lines
            resolution: Grid resolution in mm

        Returns:
            List of (x1, y1, x2, y2) line segments
        """
        try:
            # Convert angle to radians
            angle_rad = math.radians(angle)

            # Generate grid points based on resolution
            x_min, y_min, x_max, y_max = bounds
            width = x_max - x_min
            height = y_max - y_min
            diagonal = math.sqrt(width**2 + height**2)

            # Generate infill lines
            lines = []
            d = 0

            while d < diagonal:
                # Calculate line endpoints
                if angle_rad <= math.pi / 4 or angle_rad >= 3 * math.pi / 4:
                    # More horizontal lines
                    x1 = x_min - height / math.tan(angle_rad)
                    y1 = y_min
                    x2 = x_min + height / math.tan(angle_rad)
                    y2 = y_max

                    # Offset the line
                    x1 += d * math.cos(angle_rad)
                    y1 += d * math.sin(angle_rad)
                    x2 += d * math.cos(angle_rad)
                    y2 += d * math.sin(angle_rad)
                else:
                    # More vertical lines
                    x1 = x_min
                    y1 = y_min - width * math.tan(angle_rad)
                    x2 = x_max
                    y2 = y_min + width * math.tan(angle_rad)

                    # Offset the line
                    x1 += d * math.cos(angle_rad)
                    y1 += d * math.sin(angle_rad)
                    x2 += d * math.cos(angle_rad)
                    y2 += d * math.sin(angle_rad)

                # Clip line to bounds
                line = GCodeOptimizer._clip_line_to_bounds((x1, y1, x2, y2), bounds)
                if line:
                    lines.append(line)

                d += spacing

            if not lines:
                return []

            # Optimize path using nearest neighbor
            optimized = []
            remaining = lines.copy()

            # Start with the first line
            current = remaining.pop(0)
            optimized.append(current)

            while remaining:
                # Find the closest line to the current end point
                last_x2, last_y2 = current[2], current[3]

                # Find closest line (start or end point)
                closest = min(
                    remaining,
                    key=lambda s: min(
                        (s[0] - last_x2) ** 2
                        + (s[1] - last_y2) ** 2,  # Start to last end
                        (s[2] - last_x2) ** 2
                        + (s[3] - last_y2) ** 2,  # End to last end
                    ),
                )
                remaining.remove(closest)

                # Add the closest segment in the optimal direction
                start_dist = (closest[0] - last_x2) ** 2 + (closest[1] - last_y2) ** 2
                end_dist = (closest[2] - last_x2) ** 2 + (closest[3] - last_y2) ** 2

                if start_dist <= end_dist:
                    optimized.append(closest)
                else:
                    # Reverse the segment
                    optimized.append((closest[2], closest[3], closest[0], closest[1]))

                current = optimized[-1]

            # Ensure all lines are tuples of 4 floats
            return [tuple(float(x) for x in line) for line in optimized]

        except Exception as e:
            logging.error(f"Error in generate_optimized_infill: {e}")
            # Fall back to basic infill pattern if optimization fails
            return GCodeOptimizer.generate_infill_pattern(bounds, angle, spacing)

    @staticmethod
    def _clip_line_to_bounds(
        line: Tuple[float, float, float, float],
        bounds: Tuple[float, float, float, float],
    ) -> Optional[Tuple[float, float, float, float]]:
        """Clip a line segment to the given bounds using Liang-Barsky algorithm."""
        x1, y1, x2, y2 = line
        x_min, y_min, x_max, y_max = bounds

        # Check if line is completely outside bounds
        if (
            (x1 < x_min and x2 < x_min)
            or (x1 > x_max and x2 > x_max)
            or (y1 < y_min and y2 < y_min)
            or (y1 > y_max and y2 > y_max)
        ):
            return None

        # Check if line is completely inside bounds
        if (
            x_min <= x1 <= x_max
            and x_min <= x2 <= x_max
            and y_min <= y1 <= y_max
            and y_min <= y2 <= y_max
        ):
            return (x1, y1, x2, y2)

        # Use Liang-Barsky algorithm to clip the line
        dx = x2 - x1
        dy = y2 - y1
        p = [-dx, dx, -dy, dy]
        q = [x1 - x_min, x_max - x1, y1 - y_min, y_max - y1]

        u1 = 0.0
        u2 = 1.0

        for i in range(4):
            if p[i] == 0:
                if q[i] < 0:
                    return None  # Line is parallel and outside the boundary
            else:
                t = q[i] / p[i]
                if p[i] < 0:
                    u1 = max(u1, t)
                else:
                    u2 = min(u2, t)

                if u1 > u2:
                    return None  # Line is outside the boundary

        # Calculate new endpoints
        nx1 = x1 + u1 * dx
        ny1 = y1 + u1 * dy
        nx2 = x1 + u2 * dx
        ny2 = y1 + u2 * dy

        return (nx1, ny1, nx2, ny2)

    def validate_gcode(self, gcode: str) -> None:
        """
        Validate G-code commands.

        Args:
            gcode: The G-code string to validate

        Raises:
            ValueError: If any invalid G-code commands are found
        """
        # Split into lines and validate each command
        for i, line in enumerate(gcode.split("\n")):
            line = line.strip()
            if not line or line.startswith(";"):
                continue

            # Extract command and parameters
            parts = re.split(r"([A-Z][0-9]*(\.[0-9]+)?)", line)
            command = parts[1] if len(parts) > 1 else ""

            # Simple validation - check if it's a known G-code command
            if command and not re.match(r"^(G|M)[0-9]+(\.[0-9]+)?$", command):
                raise ValueError(
                    language_manager.translate(
                        "gcode_optimizer.error.invalid_command",
                        command=command,
                        line_num=i + 1,
                    )
                )

    def generate_gcode(
        self,
        stl_mesh,
        start_gcode: str = "",
        end_gcode: str = "",
        context: Optional[Dict] = None,
    ) -> Iterator[str]:
        """
        Generate G-code from an STL mesh with custom start/end G-code.

        Args:
            stl_mesh: The STL mesh to generate G-code for (can be trimesh.Trimesh, dict, or numpy array)
            start_gcode: Custom G-code to insert at the start (supports {variable} substitution)
            end_gcode: Custom G-code to insert at the end (supports {variable} substitution)
            context: Optional dictionary of variables for string formatting

        Yields:
            Chunks of G-code as strings

        Raises:
            ValueError: If there are any invalid G-code commands
        """
        # Process start G-code with variable substitution and validation
        if start_gcode:
            try:
                formatted_start = start_gcode.format(**(context or {}))
                self.validate_gcode(formatted_start)
                yield "\n".join(
                    [
                        f"; {language_manager.translate('gcode_optimizer.comment.custom_start_code')}",
                        formatted_start,
                        f"; {language_manager.translate('gcode_optimizer.comment.end_start_code')}",
                    ]
                )
            except KeyError as e:
                raise ValueError(
                    language_manager.translate(
                        "gcode_optimizer.error.missing_variable_start", error=e
                    )
                )
            except ValueError as e:
                raise  # Re-raise validation errors
            except Exception as e:
                raise ValueError(
                    language_manager.translate(
                        "gcode_optimizer.error.invalid_start_gcode", error=str(e)
                    )
                )

        try:
            # Handle different input types for stl_mesh
            if hasattr(stl_mesh, "vertices") and hasattr(stl_mesh.vertices, "shape"):
                # Handle trimesh.Trimesh objects
                vertices = stl_mesh.vertices
            elif isinstance(stl_mesh, dict) and "vertices" in stl_mesh:
                # Handle dictionary with 'vertices' key
                vertices = stl_mesh["vertices"]
            elif (
                hasattr(stl_mesh, "shape")
                and len(stl_mesh.shape) == 2
                and stl_mesh.shape[1] == 3
            ):
                # Handle numpy array of vertices
                vertices = stl_mesh
            else:
                raise ValueError(
                    language_manager.translate(
                        "gcode_optimizer.error.unsupported_mesh_format"
                    )
                )

            # Calculate Z bounds from vertices
            z_min = vertices[:, 2].min()
            z_max = vertices[:, 2].max()

            # Generate G-code for each layer
            current_z = z_min
            while current_z <= z_max:
                if hasattr(self, "_is_cancelled") and self._is_cancelled:
                    return

                layer_gcode = self._generate_layer_gcode(stl_mesh, current_z)
                if layer_gcode:
                    yield layer_gcode

                current_z += self.layer_height

        except Exception as e:
            raise ValueError(
                language_manager.translate(
                    "gcode_optimizer.error.generating_gcode", error=str(e)
                )
            )

        # Process end G-code with variable substitution and validation
        if end_gcode:
            try:
                formatted_end = end_gcode.format(**(context or {}))
                self.validate_gcode(formatted_end)
                yield "\n".join(
                    [
                        f"\n; {language_manager.translate('gcode_optimizer.comment.custom_end_code')}",
                        formatted_end,
                        f"; {language_manager.translate('gcode_optimizer.comment.end_end_code')}",
                    ]
                )
            except KeyError as e:
                raise ValueError(
                    language_manager.translate(
                        "gcode_optimizer.error.missing_variable_end", error=e
                    )
                )
            except ValueError as e:
                raise  # Re-raise validation errors
            except Exception as e:
                raise ValueError(
                    language_manager.translate(
                        "gcode_optimizer.error.invalid_end_gcode", error=str(e)
                    )
                )

    def _generate_layer_gcode(self, stl_mesh, z: float) -> str:
        """
        Generate G-code for a single layer with infill.

        Args:
            stl_mesh: The STL mesh (can be a numpy array, trimesh.Trimesh, or dict)
            z: Z-coordinate of the layer

        Returns:
            G-code for the layer as a string
        """
        # Handle different input types for stl_mesh
        if hasattr(stl_mesh, "vertices") and hasattr(stl_mesh.vertices, "shape"):
            # Handle trimesh.Trimesh objects
            vertices = stl_mesh.vertices
            faces = stl_mesh.faces
        elif (
            isinstance(stl_mesh, dict)
            and "vertices" in stl_mesh
            and "faces" in stl_mesh
        ):
            # Handle dictionary with 'vertices' and 'faces' keys
            vertices = stl_mesh["vertices"]
            faces = stl_mesh["faces"]
        elif (
            hasattr(stl_mesh, "shape")
            and len(stl_mesh.shape) == 2
            and stl_mesh.shape[1] == 3
        ):
            # Handle numpy array of vertices
            vertices = stl_mesh
            # Create simple triangular faces (assuming points form triangles in order)
            faces = (
                np.arange(len(vertices)).reshape(-1, 3)
                if len(vertices) % 3 == 0
                else None
            )
        else:
            raise ValueError(
                language_manager.translate(
                    "gcode_optimizer.error.unsupported_mesh_format"
                )
            )

        if faces is None:
            raise ValueError(
                language_manager.translate(
                    "gcode_optimizer.error.unsupported_mesh_format"
                )
            )

        # Calculate layer boundaries
        z_min = vertices[:, 2].min()
        z_max = vertices[:, 2].max()

        # Skip if this z is outside the mesh bounds
        if z < z_min or z > z_max:
            return ""

        # Generate G-code for this layer
        gcode = []
        gcode.append(f"\n; --- Layer at Z={z:.3f} ---")
        gcode.append(
            f"G1 Z{z:.3f} F{self.travel_speed * 60:.0f} ; Move to layer height"
        )

        # Add your layer generation logic here
        # For example, generate perimeters, infill, etc.

        # Example: Generate infill if enabled
        if self.infill_density > 0:
            # Get the bounds of the current layer
            layer_verts = vertices[
                (vertices[:, 2] >= z - self.layer_height / 2)
                & (vertices[:, 2] <= z + self.layer_height / 2)
            ]

            if len(layer_verts) > 0:
                x_min, y_min = layer_verts[:, :2].min(axis=0)
                x_max, y_max = layer_verts[:, :2].max(axis=0)
                bounds = (x_min, y_min, x_max, y_max)

                # Generate infill pattern
                spacing = 1.0 / (self.infill_density / 100.0)

                if str(self.infill_pattern).lower() == "gyroid":
                    infill_lines = self.generate_gyroid_infill(
                        bounds=bounds,
                        wavelength=max(spacing, self.nozzle_diameter * 2),
                        resolution=self.infill_resolution,
                        z_height=z,
                    )
                elif self.enable_optimized_infill:
                    infill_lines = self.generate_optimized_infill(
                        bounds=bounds,
                        angle=self.infill_angle,
                        spacing=spacing,
                        resolution=self.infill_resolution,
                    )
                else:
                    infill_lines = self.generate_infill_pattern(
                        bounds=bounds, angle=self.infill_angle, spacing=spacing
                    )

                # Convert infill lines to G-code
                if infill_lines:
                    gcode.append("; --- Infill ---")
                    gcode.append(f"G1 F{self.infill_speed * 60:.0f} ; Set infill speed")

                    for line in infill_lines:
                        x1, y1, x2, y2 = line
                        gcode.append(f"G1 X{x1:.3f} Y{y1:.3f} ; Move to start")
                        gcode.append(f"G1 X{x2:.3f} Y{y2:.3f} ; Draw infill line")

        return "\n".join(gcode) + "\n"

    def __init__(
        self,
        layer_height: float,
        nozzle_diameter: float,
        filament_diameter: float,
        print_speed: float,
        travel_speed: float,
        infill_speed: float,
        first_layer_speed: float,
        retraction_length: float,
        retraction_speed: float,
        z_hop: float,
        infill_density: float,
        infill_pattern: str,
        infill_angle: float,
        enable_arc_detection: bool = False,
        arc_tolerance: float = 0.05,
        min_arc_segments: int = 5,
        enable_optimized_infill: bool = False,
        infill_resolution: float = 1.0,
    ):
        """Initialize the GCodeOptimizer with print settings.

        Args:
            layer_height: Height of each layer in mm
            nozzle_diameter: Diameter of the nozzle in mm
            filament_diameter: Diameter of the filament in mm
            print_speed: Printing speed in mm/s
            travel_speed: Travel speed in mm/s
            infill_speed: Infill printing speed in mm/s
            first_layer_speed: First layer printing speed in mm/s
            retraction_length: Retraction length in mm
            retraction_speed: Retraction speed in mm/s
            z_hop: Z-hop height in mm
            infill_density: Infill density percentage (0-100)
            infill_pattern: Type of infill pattern
            infill_angle: Angle for infill lines in degrees
            enable_arc_detection: Whether to detect and use G2/G3 arcs
            arc_tolerance: Maximum deviation for arc detection
            min_arc_segments: Minimum segments per full circle
            enable_optimized_infill: Whether to use optimized infill
            infill_resolution: Resolution for optimized infill in mm
        """
        self.layer_height = layer_height
        self.nozzle_diameter = nozzle_diameter
        self.filament_diameter = filament_diameter
        self.print_speed = print_speed
        self.travel_speed = travel_speed
        self.infill_speed = infill_speed
        self.first_layer_speed = first_layer_speed
        self.retraction_length = retraction_length
        self.retraction_speed = retraction_speed
        self.z_hop = z_hop
        self.infill_density = infill_density
        self.infill_pattern = infill_pattern
        self.infill_angle = infill_angle
        self.enable_arc_detection = enable_arc_detection
        self.arc_tolerance = arc_tolerance
        self.min_arc_segments = min_arc_segments
        self.enable_optimized_infill = enable_optimized_infill
        self.infill_resolution = infill_resolution
        self.last_preview_data = None
