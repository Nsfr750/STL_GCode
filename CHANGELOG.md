# Changelog

All notable changes to this project will be documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

## [2.2.0] - 2026-11-27

### Added

- **Advanced G-code Optimization** (`scripts/gcode_optimizer.py`)
  - 2-opt improvement pass for travel path ordering
    (`optimize_travel_path_2opt`)

  - Ramer-Douglas-Peucker polyline simplification (`simplify_path`)
  - Collinear move merging (`merge_collinear_moves`)
  - G2/G3 arc fitting on planar toolpaths (`fit_arcs_in_gcode`),
    wired into the `optimize_gcode` pipeline at level 2

  - Adaptive layer heights based on surface slope
    (`calculate_adaptive_layer_heights`)

  - Volumetric flow limiting (`limit_volumetric_flow`)
  - Coasting/wipe support (`apply_coasting_wipe`)
  - Seam position strategies (`optimize_seam_position`):
    nearest, rear, sharpest corner, random

  - Gyroid infill pattern (`generate_gyroid_infill`)
  - Marlin-style junction deviation speed limiting
    (`junction_deviation_speed`)

  - Configurable `optimize_gcode` options dict

- **Non-Planar Slicing** (`scripts/nonplanar_slicer.py`)
  - `NonPlanarSlicer` builds a rasterized height field of the model's
    top surface and modulates top-layer toolpath Z so it follows the
    surface, removing stair-stepping on shallow curves

  - Slope limiting, smoothing passes and transition-plane clamping for
    nozzle clearance safety

  - G-code post-processing: `modulate_gcode` rewrites the top N layers
  - Feasibility `analyze()` with warnings
  - Settings UI: enable/disable, layer count, max slope, surface
    resolution, smoothing (Settings > Advanced)

- **Project Files** (`scripts/project.py`)
  - Save/load sessions as `.stlproj` JSON project files
  - Stores all slicer settings, the loaded STL path and optionally
    embedded G-code

  - Versioned document format with validation and helpful errors
  - New File menu entries: "Open Project..." (Ctrl+Shift+O) and
    "Save Project..." (Ctrl+Shift+S)

- **Comprehensive Settings Manager** (`scripts/settings_dialog.py`)
  - Named settings profiles: save, load, list and delete via
    `SettingsManager` (stored in `config/profiles/`)

  - Import/export of settings to arbitrary JSON files

- **G-code Version Control** (`scripts/gcode_vcs.py`)
  - `GCodeVersionStore` keeps timestamped snapshots of saved G-code in
    `.gcode_versions/` next to the output file

  - Automatic snapshot on every "Save G-code" operation
  - Version list/restore/diff APIs with retention pruning

- **UI Improvements**
  - New keyboard shortcuts: Settings (Ctrl+,), Toggle Infill (Ctrl+I),
    3D view presets (Ctrl+1..4), Reset View (Ctrl+R),
    Check for Updates (Ctrl+U)

  - 3D view navigation: Top/Front/Side/Iso preset buttons, Zoom Fit
    button, and matching View menu entries

- **Update System Improvements**
  - Added support for GitHub API-based version checking
  - Configuration now stored in `config/updates.json`
  - Automatic version detection from `scripts/version.py`
  - Better error handling and user feedback for update checks

### Changed

- **G-code Generation** (`scripts/workers.py`, `main.py`)
  - Generation now merges defaults with settings saved via the
    Settings dialog instead of using only hardcoded values

  - Per-layer optimization pipeline applied during generation
  - Adaptive layer heights and non-planar top layers supported
    through settings

- **Update Checker**
  - Refactored to use instance-based `LanguageManager`
  - Improved handling of GitHub API responses
  - More robust version comparison logic
  - Better logging for update-related operations

### Fixed

- Fixed issue with update configuration file location
- Fixed version string parsing in update checker
- Resolved language manager initialization issues
- Fixed error when checking for updates without internet connection
- Fixed missing `language_manager` import in `gcode_optimizer.py`
  that would raise `NameError` when generating G-code with custom
  start/end code

- Fixed `UpdateChecker` constructor call in `main.py` that raised
  `TypeError` on every startup (invalid `repo_owner`/`repo_name`
  kwargs)

- Fixed `tests/test_run.py` blocking pytest collection on `input()`

---

## [2.1.0] - 2025-12-08

### Added

- **Build & Distribution**
  - Added Nuitka compilation support for creating standalone executables
  - Created NSIS installer script for Windows distribution
  - Added automatic dependency management in build process
  - Implemented version management in build scripts

### Changed

- **Build System**
  - Updated build process to include all required assets and translations
  - Improved Windows compatibility with proper console handling
  - Enhanced build script with better error handling and logging

### Fixed

- **Dependencies**
  - Resolved matplotlib and PIL compatibility issues
  - Fixed Windows console handling in compiled executables
  - Addressed path resolution issues in compiled version

## [2.1.0-beta] - 2025-07-24

### Added

- **New Features**
  - Added support for progressive STL loading
  - Implemented G-code preview with layer navigation
  - Added support for custom printer profiles
  - Added ability to save/load print settings

### Changed

- **UI Improvements**
  - Redesigned settings dialog
  - Improved 3D view controls
  - Enhanced tooltips and status messages

### Fixed

- Various bug fixes and performance improvements

## [2.0.0] - 2025-07-11

### ⚠️ BREAKING CHANGES

- **Complete UI Rewrite**: Migrated from Tkinter to PyQt6
  - Requires Python 3.8 or higher
  - New dependency on PyQt6 and PyQt6-WebEngine
  - Updated all UI components to use Qt widgets
  - Removed Tkinter dependencies

### Added

- **New UI Framework**
  - Modern, native-looking interface with PyQt6
  - Dark theme support
  - Dockable panels for flexible workspace
  - High DPI display support
  - Improved keyboard shortcuts

- **Documentation**
  - Integrated markdown documentation viewer
  - Help menu with access to documentation
  - In-app documentation browser
  - Support for multiple documentation files

- **G-code Validation & Simulation**
  - Real-time G-code validation with visual feedback
  - Syntax highlighting for G-code editor
  - Printer compatibility checks
  - Safety validation (temperature, feedrate, etc.)
  - Interactive 3D simulation of G-code
  - Layer-by-layer simulation controls
  - Simulation speed adjustment

- **Performance Improvements**
  - Background processing for large files
  - Incremental loading of STL and G-code files
  - Memory-efficient processing
  - Progressive loading for better responsiveness

- **Advanced Features**
  - Custom start/end G-code support
  - G-code optimization algorithms
  - Toolpath visualization
  - Multiple view modes for G-code simulation
  - Export simulation results

- **Log Viewer**
  - Real-time log monitoring
  - Filter logs by level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
  - Color-coded log messages
  - Clear logs button
  - Auto-scrolling with pause option
  - Log file monitoring in root directory

- **Update System**
  - Automatic update checking
  - Manual update check option
  - Version comparison
  - Update notifications

- **Enhanced G-code Generation**
  - More realistic 3D printing G-code output
  - Improved toolpath generation
  - Better support for different printer firmwares
  - Added G-code validation

### Changed

- Complete backend rewrite for better performance and maintainability
- Improved error handling and user feedback
- Updated all dependencies to latest stable versions
- Enhanced 3D visualization with better performance
- More accurate G-code generation
- **UI/UX Improvements**
  - Redesigned main window layout
  - Modern icons and styling
  - Better error messages and user feedback
  - Improved file dialogs
  - More responsive interface
  - Enhanced menu structure

- **Code Quality**
  - Refactored codebase for better maintainability
  - Added type hints
  - Improved error handling
  - Better separation of concerns
  - Modular architecture with scripts directory

### Fixed

- Memory leaks in file handling
- Issues with high DPI displays
- Problems with non-ASCII characters in file paths
- Various UI glitches and visual artifacts
- G-code parsing and generation bugs
- Fixed log viewer file path issues
- Resolved update checker time import error
- Fixed menu bar visibility issues
- Addressed various UI layout problems
- Fixed G-code viewer line number rendering

### Removed

- Tkinter-based UI components
- Outdated dependencies
- Legacy code no longer in use
- Customtkinter dependency for better compatibility

### Known Issues

- Some advanced G-code commands may not be fully supported in simulation
- Performance may degrade with extremely large models on lower-end systems
- Some UI elements may need adjustment for non-standard display scaling

### Migration Guide

- Users should uninstall previous versions before installing v2.0.0
- Configuration files from previous versions are not compatible
- Custom scripts may need updates to work with the new API

### Contributors

- Nsfr750 - Main developer
- [Other Contributors] - For their valuable contributions

### Dependencies

- Added: PyQt6 (>=6.4.0), PyQt6-WebEngine
- Updated: numpy, numpy-stl, matplotlib
- Removed: All Tkinter dependencies

---

## [1.2.0] - 2025-06-23

### Added

- **Update System**
  - Automatic update checking on startup
  - Manual update check from Help menu
  - Version comparison functionality
  - User notifications for available updates
  - GitHub release integration for update checking

### Changed

- Updated to stable release (removed beta status)
- Improved error handling for update checks
- Enhanced version management system

### Fixed

- Fixed STL import issue by switching from `stl` to `numpy-stl` package
- Improved compatibility with Python 3.12
- Fixed various UI responsiveness issues

### Dependencies

- Replaced `stl` with `numpy-stl` for better compatibility
- Updated minimum required versions for several dependencies
- Removed redundant dependencies

---

## [1.1.0-beta] - 2025-05-20

### Added

- **G-code Viewer**
  - Syntax-highlighted G-code viewing with color-coded commands
  - Line numbers with current line indicator
  - Search functionality with highlighting
  - Read-only view with scroll support
  - Status bar showing line and character counts
  - Support for multiple file formats (G-code, NC)
  - Save As functionality for modified G-code

- **UI Improvements**
  - Modern ttk-themed interface with improved styling
  - Left panel controls for better organization
  - Status bar with operation status
  - Progress bar for file operations
  - File history tracking and recent files menu
  - Persistent configuration system
  - Improved menu structure and organization

- **Features**
  - File list with status indicators
  - Enhanced 3D preview with rotation controls
  - Auto-scaling for better visualization
  - Improved error handling and logging
  - Configuration system for persistent settings

### Changed

- **UI/UX**
  - Modernized UI with ttk themed widgets
  - Improved button styling and spacing
  - Enhanced menu organization
  - Better layout for 3D preview area
  - Removed customtkinter dependency for better compatibility

- **Code**
  - Restructured main application file for better clarity
  - Improved error handling patterns
  - Enhanced logging system
  - Better code organization

### Fixed

- **Bugs**
  - Removed duplicated menu definitions
  - Fixed ttk import issues
  - Enhanced error handling for file operations
  - Improved progress tracking during conversions
  - Fixed window resizing issues
  - Enhanced file dialog handling

### Removed

- Customtkinter dependency for better compatibility

## [1.0.1-beta] - 2025-05-20

### Added

- **Core Functionality**
  - STL file opening and visualization
  - Basic G-code conversion
  - Menu system with Help, About, and Sponsor options
  - Basic UI with file open and convert buttons
  - Version tracking system
  - Basic error handling

### Known Issues

- No file history tracking
- No progress indication during conversions
- Basic error handling only
- No persistent configuration
- Limited file format support

## [1.0.0-beta] - 2025-05-20

### Added

- Initial project setup
- Basic STL file handling
- 3D visualization using matplotlib
- Basic GUI structure with Tkinter
- Version tracking system
- Initial error handling
- Basic logging capabilities

### Known Issues

- Basic UI implementation
- Limited error handling
- No configuration persistence
- Basic file operations only
