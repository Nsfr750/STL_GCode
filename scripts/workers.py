import logging
from scripts.logger import get_logger
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, QThread
from typing import Dict, Any, Optional, Tuple
import numpy as np
from stl import mesh
from scripts.gcode_optimizer import GCodeOptimizer

logger = get_logger(__name__)


class GCodeGenerationWorker(QObject):
    """Worker class for generating G-code in a background thread."""

    # Signals
    finished = pyqtSignal()
    error = pyqtSignal(str)
    progress = pyqtSignal(int, int)  # current, total
    gcode_chunk = pyqtSignal(str)  # Emit chunks of G-code
    preview_ready = pyqtSignal(dict)  # Emit preview data

    def __init__(self, stl_mesh: mesh.Mesh, settings: Dict[str, Any]):
        """Initialize the worker with STL mesh and settings.

        Args:
            stl_mesh: The STL mesh to process
            settings: Dictionary containing all generation settings
        """
        super().__init__()
        self.stl_mesh = stl_mesh
        self.settings = settings
        self._is_cancelled = False

    @pyqtSlot()
    def cancel(self):
        """Request cancellation of the current operation."""
        self._is_cancelled = True
        logger.debug("G-code generation cancellation requested")

    @pyqtSlot()
    def generate(self):
        """Generate G-code from the STL mesh."""
        try:
            # Extract Z coordinates for layer calculation
            if hasattr(self.stl_mesh, "vertices"):
                # Handle trimesh object
                z_coords = self.stl_mesh.vertices[:, 2]
            elif isinstance(self.stl_mesh, dict) and "vertices" in self.stl_mesh:
                # Handle dictionary mesh
                z_coords = self.stl_mesh["vertices"][:, 2]
            else:
                error_msg = "Unsupported mesh format. Expected trimesh object or dictionary with 'vertices' key."
                logger.error(error_msg)
                self.error.emit(error_msg)
                return

            # Calculate total layers
            z_min, z_max = np.min(z_coords), np.max(z_coords)
            total_layers = int((z_max - z_min) / self.settings["layer_height"]) + 1

            logger.info(
                f"Calculated {total_layers} layers (z: {z_min:.2f}mm to {z_max:.2f}mm, height: {z_max - z_min:.2f}mm)"
            )

            # Initialize progress
            self.progress.emit(0, total_layers)

            # Create G-code generator
            gcode_generator = self._generate_gcode()

            # Process G-code in chunks
            for i, chunk in enumerate(gcode_generator):
                if self._is_cancelled:
                    logger.info("G-code generation cancelled by user")
                    break

                # Emit progress
                progress = min(int((i / total_layers) * 100), 100)
                self.progress.emit(progress, total_layers)

                # Emit G-code chunk
                self.gcode_chunk.emit(chunk)

                # Allow other events to be processed
                QThread.yieldCurrentThread()

            logger.info("G-code generation completed successfully")

        except Exception as e:
            error_msg = f"Error in G-code generation: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.error.emit(error_msg)
        finally:
            self.finished.emit()

    def _generate_gcode(self):
        """
        Generator that yields chunks of G-code from the STL mesh.

        Yields:
            str: Chunks of G-code strings
        """
        try:
            # Extract vertices and faces from the mesh
            if hasattr(self.stl_mesh, "vertices") and hasattr(self.stl_mesh, "faces"):
                # Handle trimesh object
                vertices = self.stl_mesh.vertices
                faces = self.stl_mesh.faces
            elif (
                isinstance(self.stl_mesh, dict)
                and "vertices" in self.stl_mesh
                and "faces" in self.stl_mesh
            ):
                # Handle dictionary mesh
                vertices = self.stl_mesh["vertices"]
                faces = self.stl_mesh["faces"]
            else:
                error_msg = "Unsupported mesh format. Expected trimesh object or dictionary with 'vertices' and 'faces' keys."
                logger.error(error_msg)
                self.error.emit(error_msg)
                return

            # Get settings
            layer_height = self.settings.get("layer_height", 0.2)
            feed_rate = self.settings.get("feed_rate", 1000)
            travel_speed = self.settings.get("travel_speed", 2000)
            z_hop = self.settings.get("z_hop", 1.0)
            infill_density = self.settings.get("infill_density", 20)
            if infill_density <= 1.0:
                infill_density *= 100.0  # Normalize 0-1 range to percent

            # G-code optimization options
            optimize_options = {
                "remove_redundant_moves": self.settings.get(
                    "remove_redundant_moves", True
                ),
                "combine_coincident_moves": self.settings.get(
                    "combine_coincident_moves", True
                ),
                "smooth_extrusion": True,
                "enable_arc_detection": self.settings.get(
                    "enable_arc_detection", False
                ),
                "arc_tolerance": self.settings.get("arc_tolerance", 0.1),
                "min_arc_points": self.settings.get("min_arc_segments", 8),
                "max_volumetric_speed": self.settings.get("max_volumetric_speed", 0.0),
                "filament_diameter": self.settings.get("filament_diameter", 1.75),
            }
            optimize_level = (
                2 if self.settings.get("enable_path_optimization", True) else 0
            )

            # Non-planar slicing setup
            nonplanar = None
            if self.settings.get("enable_nonplanar", False):
                try:
                    from scripts.nonplanar_slicer import NonPlanarSlicer

                    nonplanar = NonPlanarSlicer(
                        vertices=vertices,
                        faces=faces,
                        layer_height=layer_height,
                        num_layers=self.settings.get("nonplanar_layers", 4),
                        max_slope_deg=self.settings.get("nonplanar_max_slope", 30.0),
                        resolution=self.settings.get("nonplanar_resolution", 0.5),
                        smoothing_passes=self.settings.get("nonplanar_smoothing", 3),
                        z_hop=z_hop,
                    )
                    analysis = nonplanar.analyze()
                    for warning in analysis.warnings:
                        logger.warning(f"Non-planar slicing: {warning}")
                    if not analysis.feasible:
                        logger.warning(
                            "Non-planar slicing not feasible for this model, "
                            "falling back to planar layers"
                        )
                        nonplanar = None
                    else:
                        logger.info(
                            f"Non-planar slicing enabled: transition at "
                            f"Z={analysis.transition_z:.3f}, "
                            f"amplitude {analysis.max_amplitude:.2f}mm"
                        )
                except Exception as e:
                    logger.error(
                        f"Failed to initialize non-planar slicing: {e}", exc_info=True
                    )
                    nonplanar = None

            # Calculate Z range
            z_coords = vertices[:, 2]
            z_min, z_max = np.min(z_coords), np.max(z_coords)

            # Adaptive layer heights
            if self.settings.get("enable_adaptive_layers", False):
                layer_z_values = GCodeOptimizer.calculate_adaptive_layer_heights(
                    vertices,
                    faces=faces,
                    min_layer=self.settings.get("min_layer_height", 0.05),
                    max_layer=self.settings.get("max_layer_height", 0.3),
                    base_layer=layer_height,
                )
                if len(layer_z_values) < 2:
                    layer_z_values = None
            else:
                layer_z_values = None

            # Generate layers
            current_z = z_min + layer_height  # Start just above the bottom

            # Start G-code with initialization
            gcode = [
                "; G-code generated by STL to GCode Converter",
                "G21 ; Set units to millimeters",
                "G90 ; Use absolute positioning",
                f"G1 F{travel_speed} ; Set travel speed",
                "M104 S200 ; Start heating extruder",
                "M140 S60 ; Start heating bed",
                "G28 ; Home all axes",
                "G1 Z5 F5000 ; Lift nozzle",
                "M190 S60 ; Wait for bed temperature",
                "M109 S200 ; Wait for extruder temperature",
                "G92 E0 ; Reset extruder position",
                "G1 E-1 F300 ; Retract a little",
                "G1 Z0.4 F3000 ; Move nozzle up",
                "G1 X3.2 Y100.0 Z0.3 F5000.0 ; Move to start position",
                "G1 X3.2 Y20.2 Z0.3 F1500.0 E15 ; Draw first line",
                "G1 X3.2 Y20.2 Z0.3 F5000.0 ; Move to side a little",
                "G1 X3.2 Y20.2 Z0.2 F5000.0 ; Move to start position",
                "G1 X3.2 Y20.2 Z0.2 F1500.0 E30 ; Draw second line",
                "G92 E0 ; Reset extruder",
                "G1 Z2.0 F3000 ; Move Z up a bit",
            ]

            # Yield initial G-code
            yield "\n".join(gcode) + "\n"

            # Process each layer (adaptive heights when enabled)
            if layer_z_values:
                # heights[0] == z_min; first printed layer is the next entry
                layer_iter = iter(layer_z_values[1:])
                current_z = next(layer_iter, z_max + 1)
            else:
                layer_iter = None
            while current_z <= z_max and not self._is_cancelled:
                # Generate G-code for this layer
                layer_gcode = [
                    f"\n; Layer at Z={current_z:.3f}",
                    f"G1 Z{current_z:.3f} F{feed_rate} ; Move to layer height",
                ]

                # Find all faces that intersect with this layer
                for face in faces:
                    # Get the three vertices of the face
                    v1, v2, v3 = vertices[face[0]], vertices[face[1]], vertices[face[2]]

                    # Check if this face intersects with the current layer
                    z_values = [v1[2], v2[2], v3[2]]
                    min_z, max_z = min(z_values), max(z_values)

                    if min_z <= current_z <= max_z:
                        # This face is part of the current layer
                        # Move to first point (with Z hop if needed)
                        layer_gcode.append(
                            f"G1 X{v1[0]:.3f} Y{v1[1]:.3f} Z{current_z+z_hop:.3f} F{travel_speed}"
                        )
                        layer_gcode.append(f"G1 Z{current_z:.3f} F{feed_rate}")

                        # Draw the triangle
                        layer_gcode.append(
                            f"G1 X{v1[0]:.3f} Y{v1[1]:.3f} Z{current_z:.3f} F{feed_rate}"
                        )
                        layer_gcode.append(
                            f"G1 X{v2[0]:.3f} Y{v2[1]:.3f} Z{current_z:.3f} F{feed_rate}"
                        )
                        layer_gcode.append(
                            f"G1 X{v3[0]:.3f} Y{v3[1]:.3f} Z{current_z:.3f} F{feed_rate}"
                        )
                        layer_gcode.append(
                            f"G1 X{v1[0]:.3f} Y{v1[1]:.3f} Z{current_z:.3f} F{feed_rate}"
                        )

                        # Lift nozzle
                        layer_gcode.append(f"G1 Z{current_z+z_hop:.3f} F{travel_speed}")

                # Add infill if needed
                if infill_density > 0 and current_z < z_max:
                    # Simple infill pattern (this can be enhanced)
                    layer_gcode.extend(
                        [
                            "; Infill",
                            f"G1 X0 Y0 Z{current_z:.3f} F{travel_speed}",
                            f"G1 X100 Y100 Z{current_z:.3f} F{feed_rate}",
                            f"G1 X0 Y100 Z{current_z:.3f} F{feed_rate}",
                            f"G1 X100 Y0 Z{current_z:.3f} F{feed_rate}",
                            f"G1 Z{current_z+z_hop:.3f} F{travel_speed}",
                        ]
                    )

                # Apply optimization passes to this layer
                if optimize_level > 0:
                    layer_gcode = GCodeOptimizer.optimize_gcode(
                        layer_gcode, optimize_level, optimize_options
                    )

                # Apply non-planar Z modulation to top layers
                if nonplanar is not None:
                    np_index = nonplanar.layer_index_for_z(current_z)
                    if np_index is not None:
                        layer_gcode = nonplanar.transform_gcode_layer(
                            layer_gcode, np_index
                        )
                        layer_gcode.insert(0, f"; --- non-planar layer {np_index} ---")

                # Yield the G-code for this layer
                yield "\n".join(layer_gcode) + "\n"

                # Move to next layer
                if layer_iter is not None:
                    try:
                        current_z = next(layer_iter)
                    except StopIteration:
                        break
                else:
                    current_z += layer_height

            # End G-code
            end_gcode = [
                "\n; End G-code",
                "M104 S0 ; Turn off extruder",
                "M140 S0 ; Turn off bed",
                "G91 ; Use relative positioning",
                "G1 E-1 F300 ; Retract filament",
                f"G1 Z{z_hop} E-5 F3000 ; Lift and retract",
                "G90 ; Use absolute positioning",
                "G28 X0 ; Home X axis",
                "M84 ; Disable steppers",
            ]

            yield "\n".join(end_gcode) + "\n"

        except Exception as e:
            error_msg = f"Error generating G-code: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.error.emit(error_msg)
            raise


class STLLoadingWorker(QObject):
    """Worker class for loading STL files in chunks in a background thread."""

    # Signals
    chunk_loaded = pyqtSignal(dict)  # Emitted when a chunk of STL data is loaded
    loading_finished = pyqtSignal()  # Emitted when loading is complete
    error_occurred = pyqtSignal(str)  # Emitted when an error occurs
    progress_updated = pyqtSignal(int, int)  # current, total

    def __init__(self, stl_processor, chunk_size=1000):
        """Initialize the STL loading worker.

        Args:
            stl_processor: Instance of MemoryEfficientSTLProcessor
            chunk_size: Number of triangles to process in each chunk
        """
        super().__init__()
        self.stl_processor = stl_processor
        self.chunk_size = chunk_size
        self._is_cancelled = False

        # Log STL processor info
        if hasattr(stl_processor, "_header"):
            logger.debug(f"STL header: {str(stl_processor._header)}")
        else:
            logger.warning("No STL header found")

    @pyqtSlot()
    def start_loading(self):
        """Start the loading process in the background thread."""
        logger.info("STL loading worker started")

        try:
            # Get total number of triangles for progress reporting
            if not hasattr(self.stl_processor, "_header") or not hasattr(
                self.stl_processor._header, "num_triangles"
            ):
                error_msg = "STL processor is missing required header information"
                logger.error(error_msg)
                self.error_occurred.emit(error_msg)
                return

            total_triangles = self.stl_processor._header.num_triangles
            logger.info(f"Total triangles to process: {total_triangles}")

            if total_triangles <= 0:
                error_msg = (
                    f"Invalid number of triangles in STL file: {total_triangles}"
                )
                logger.error(error_msg)
                self.error_occurred.emit(error_msg)
                return

            # Initialize triangle collection
            vertices = []
            faces = []
            processed_triangles = 0

            logger.debug("Starting triangle iteration...")

            # Process triangles in chunks
            for i, triangle in enumerate(self.stl_processor.iter_triangles()):
                if self._is_cancelled:
                    logger.info("Loading cancelled by user")
                    break

                # Add triangle to current chunk
                # Each triangle has 3 vertices, each with 3 coordinates (x,y,z)
                # So we add 9 elements to the vertices list per triangle
                triangle_vertices = triangle.vertices  # This is already a 3x3 array

                # Extend the vertices list with all 9 coordinates (3 vertices * 3 coords each)
                vertices.extend(
                    [
                        triangle_vertices[0][0],
                        triangle_vertices[0][1],
                        triangle_vertices[0][2],
                        triangle_vertices[1][0],
                        triangle_vertices[1][1],
                        triangle_vertices[1][2],
                        triangle_vertices[2][0],
                        triangle_vertices[2][1],
                        triangle_vertices[2][2],
                    ]
                )

                # Add face indices for this triangle
                base_idx = len(vertices) // 3 - 3  # Each vertex is 3 coordinates
                faces.append([base_idx, base_idx + 1, base_idx + 2])
                processed_triangles += 1

                # Emit chunk if we've reached chunk size or end of file
                if (
                    len(vertices) >= self.chunk_size * 9
                ):  # 3 vertices * 3 coordinates per triangle
                    self._emit_chunk(
                        vertices, faces, processed_triangles, total_triangles
                    )
                    vertices = []
                    faces = []

                # Allow other events to be processed
                QThread.yieldCurrentThread()

            # Emit any remaining triangles
            if vertices and not self._is_cancelled:
                self._emit_chunk(
                    vertices, faces, processed_triangles, total_triangles, is_final=True
                )

            if not self._is_cancelled:
                logger.info("STL loading completed successfully")
                self.loading_finished.emit()

        except Exception as e:
            error_msg = f"Error loading STL file: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.error_occurred.emit(error_msg)
        finally:
            # Clean up resources
            try:
                if hasattr(self.stl_processor, "close"):
                    self.stl_processor.close()
            except Exception as e:
                logger.error(f"Error closing STL processor: {str(e)}")

    def _emit_chunk(
        self, vertices, faces, processed_triangles, total_triangles, is_final=False
    ):
        """Emit a chunk of STL data with proper progress information."""
        progress = (processed_triangles / total_triangles) * 100.0

        # Only emit progress if it's the final chunk or if progress has changed significantly
        if (
            is_final
            or processed_triangles % 100 == 0
            or not hasattr(self, "_last_progress")
            or abs(progress - getattr(self, "_last_progress", 0)) >= 1.0
        ):  # At least 1% change

            status_msg = f"Loading STL... {progress:.1f}%"

            logger.debug(
                f"Emitting chunk with {len(vertices)//3} triangles, progress: {progress:.1f}%"
            )

            # Emit progress update
            self.progress_updated.emit(int(progress), 100)

            # Update last progress
            self._last_progress = progress

        # Emit the chunk data
        self.chunk_loaded.emit(
            {
                "vertices": vertices,
                "faces": faces,
                "progress": progress,
                "is_final": is_final,
            }
        )

    def cancel(self):
        """Cancel the loading process."""
        self._is_cancelled = True
        logger.debug("STL loading cancellation requested")
