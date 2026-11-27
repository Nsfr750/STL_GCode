# Release Notes

## v2.2.0 — 2026-11-27

This release delivers the **Advanced Features** milestone: sophisticated
G-code optimization algorithms, non-planar slicing, project files, a
comprehensive settings manager, and G-code version control.

### Highlights

#### Advanced G-code Optimization

The `GCodeOptimizer` pipeline now includes:

- **Travel path optimization** — nearest-neighbor ordering plus a 2-opt
  improvement pass reduces total travel distance

- **Path simplification** — Ramer-Douglas-Peucker tolerance-based
  simplification removes redundant segments

- **Collinear move merging** — consecutive collinear moves are combined
- **Arc fitting** — planar toolpaths are converted to G2/G3 arc moves
  at optimization level 2

- **Adaptive layer heights** — finer layers on steep surfaces, thicker
  on flat ones

- **Volumetric flow limiting** — extrusion is capped at the configured
  mm³/s limit of the hotend

- **Coasting & wipe** — stops extrusion early and wipes to reduce
  stringing

- **Seam positioning** — nearest, rear, sharpest-corner or random
  strategies

- **Gyroid infill** — new infill pattern generated via marching squares
- **Junction deviation** — Marlin-style cornering speed limiting

#### Non-Planar Slicing

The new `NonPlanarSlicer` modulates the Z coordinate of the top layers
so the printed surface follows the model's curved geometry instead of
producing stair-stepped layers. Includes slope limiting, smoothing and
a transition-plane clamp for nozzle safety. Configurable in
**Settings → Advanced → Non-Planar Slicing**.

#### Project Files

Save and restore complete sessions as `.stlproj` files containing all
slicer settings, the STL path and optionally the generated G-code.
Available under **File → Open/Save Project…** (`Ctrl+Shift+O` /
`Ctrl+Shift+S`).

#### Comprehensive Settings Manager

- Named **profiles** stored in `config/profiles/` for different
  printers and materials

- **Import/export** of settings as JSON files

#### G-code Version Control

Every saved G-code file is automatically snapshotted into a
`.gcode_versions/` folder (timestamped, up to 20 versions). Versions
can be listed, diffed and restored via the `GCodeVersionStore` API.

#### Keyboard Shortcuts & Navigation

- New shortcuts: `Ctrl+,` Settings, `Ctrl+I` Toggle Infill,
  `Ctrl+1..4` view presets, `Ctrl+R` Reset View, `Ctrl+U` Check Updates

- 3D view preset buttons (Top/Front/Side/Iso) and **Zoom Fit**

### Bug Fixes

- Fixed `UpdateChecker` startup crash (`TypeError` on invalid kwargs)
- Fixed missing `language_manager` import raising `NameError` when
  generating G-code with custom start/end code

- Fixed `tests/test_run.py` blocking pytest collection

### Upgrade Notes

- Version bumped to **2.2.0** (`version.py`, `scripts/version.py`,
  `scripts/__init__.py`)

- New settings keys ship with safe defaults — no migration required
- New test suites: `test_gcode_optimizer.py`,
  `test_nonplanar_slicer.py`, `test_project.py`,
  `test_vcs_settings.py` (80 tests total)
