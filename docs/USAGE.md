# User Guide

> [!TIP]
> Looking for quick answers? Try our [FAQ section](#frequently-asked-questions) or use `Ctrl+F` to search this page!

## Table of Contents

- [🖥️ Interface Overview](#interface-overview)
- [🛠 Basic Workflow](#basic-workflow)
- [⚡ Advanced Features](#advanced-features)
- [⌨️ Keyboard Shortcuts](#keyboard-shortcuts)
- [🔧 Troubleshooting](#troubleshooting)
- [❓ FAQ](#frequently-asked-questions)

---

## Interface Overview

```mermaid
graph TD
    A[Menu Bar] --> B[Toolbar]
    B --> C[3D Preview]
    B --> D[G-code Viewer]
    C --> E[Status Bar]
    D --> E
    E --> F[Progress]
    E --> G[Memory Usage]
    E --> H[FPS Counter]
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#9f9,stroke:#333,stroke-width:2px
    style D fill:#f99,stroke:#333,stroke-width:2px
    style E fill:#ddd,stroke:#333,stroke-width:2px
```

### Main Components

#### 1. Menu Bar

- **File**: Open/Save projects, import/export files
- **Edit**: Undo/Redo, preferences
- **View**: Toggle panels, reset view
- **Tools**: Advanced utilities
- **Help**: Documentation and support

#### 2. Toolbar

| Icon | Function | Shortcut |
| ------ | ---------- | ---------- |
| 📁   | Open File | `Ctrl+O` |
| 💾   | Save G-code | `Ctrl+S` |
| 🔄   | Refresh View | `F5` |
| 🔍   | Zoom to Fit | `F` |

#### 3. 3D Preview

- Rotate: `Left-click + drag`
- Pan: `Right-click + drag`
- Zoom: `Mouse wheel`
- Reset view: `Home`

#### 4. G-code Viewer

```gcode
; Sample G-code preview
G28 ; Home all axes
G1 Z5 F5000 ; Lift nozzle
G1 X10 Y10 F3000 ; Move to start
```

---

## 🛠 Basic Workflow

### 1. Importing Models

- Click `File > Open` or drag-drop STL files
- Supported formats: `.stl`, `.obj`, `.3mf`
- Multiple files can be loaded simultaneously

### 2. Model Preparation

- Use the transform tools to position your model
- Check for potential printing issues
- Adjust print settings as needed

### 3. Generate G-code

1. Click the `Generate G-code` button
2. Monitor progress in the status bar
3. Preview the toolpath in the 3D view

### 4. Export & Print

- Save G-code to your computer
- Transfer to your 3D printer
- Or send directly to OctoPrint

---

## Advanced Features

### Custom Profiles

Create and save custom print profiles for different materials:

```python
{
  "profile_name": "PLA_Quality",
  "nozzle_temp": 210,
  "bed_temp": 60,
  "print_speed": 60,
  "retraction": {
    "enable": true,
    "distance": 5,
    "speed": 45
  }
}
```

### Post-Processing Scripts

Add custom G-code scripts to run before/after printing:

```gcode
; Start G-code
M140 S{material_bed_temperature} ; Set bed temp
M190 S{material_bed_temperature} ; Wait for bed
M104 S{material_print_temperature} ; Set nozzle temp
M109 S{material_print_temperature} ; Wait for nozzle
G28 ; Home all axes
G29 ; Auto bed leveling
```

### Project Files

Save the complete working session — all slicer settings, the loaded STL
file path, and optionally the generated G-code — as a `.stlproj` file:

- **File → Save Project…** (`Ctrl+Shift+S`) writes the project.
- **File → Open Project…** (`Ctrl+Shift+O`) restores settings and
  reloads the model and G-code.

### Non-Planar Slicing

The top surface of the model can be printed with curved layers that
follow its shape, removing stair-stepping artifacts on shallow curves
and domes. Enable and tune it under **Settings → Advanced →
Non-Planar Slicing**:

- **Layers**: how many top layers are curved
- **Max slope**: slope limit for nozzle safety
- **Resolution / smoothing**: quality of the surface height field

### G-code Optimization

The optimizer (Settings → Optimization) supports advanced algorithms:
2-opt travel path ordering, Douglas-Peucker simplification, collinear
move merging, G2/G3 arc fitting, adaptive layer heights, volumetric
flow limiting, coasting/wipe, seam positioning and gyroid infill.

### G-code Version Control

Every time a G-code file is saved, a timestamped snapshot is stored in
a `.gcode_versions/` folder next to the file. Previous versions can be
listed, diffed and restored through the `GCodeVersionStore` API.

### Settings Profiles

`SettingsManager` supports named profiles (`save_profile`,
`load_profile`, `list_profiles`, `delete_profile`) stored under
`config/profiles/`, plus `export_settings`/`import_settings` for
sharing configuration as JSON files.

---

## Keyboard Shortcuts

### File Operations

| Shortcut       | Action                |
| ---------------- | ----------------------- |
| `Ctrl+O`       | Open STL file         |
| `Ctrl+G`       | Open G-code file      |
| `Ctrl+S`       | Save G-code           |
| `Ctrl+Shift+O` | Open project file     |
| `Ctrl+Shift+S` | Save project file     |
| `Ctrl+Q`       | Quit application      |
| `F5`           | Generate G-code       |

### View

| Shortcut  | Action                  |
| ----------- | ------------------------- |
| `Ctrl+1`  | Top view                |
| `Ctrl+2`  | Front view              |
| `Ctrl+3`  | Side view               |
| `Ctrl+4`  | Isometric view          |
| `Ctrl+R`  | Reset 3D view           |
| `Ctrl+I`  | Toggle infill display   |
| `Ctrl+L`  | Toggle log viewer       |
| `F12`     | Toggle log viewer       |

### Other

| Shortcut  | Action                |
| ----------- | ----------------------- |
| `Ctrl+,`  | Open settings         |
| `Ctrl+U`  | Check for updates     |
| `F1`      | Help documentation    |

---

## Troubleshooting

### Common Issues

#### 1. Model Won't Load

✅ **Solution**:

- Check file format (.stl, .obj, .3mf)
- Ensure file isn't corrupted
- Try repairing the mesh

#### 2. G-code Generation Fails

✅ **Solution**:

- Check model for errors
- Verify print settings
- Update to latest version

#### 3. Poor Print Quality

✅ **Solution**:

- Calibrate your printer
- Adjust layer height
- Check filament quality

---

## Frequently Asked Questions

### How do I update the software?

> [!NOTE]
> The application checks for updates automatically on startup. You can also manually check under `Help > Check for Updates`.

### Can I use custom G-code scripts?

> Yes! You can add custom start/end G-code in the printer settings.

### Is there a dark mode?

> Absolutely! Enable it in `Preferences > Appearance > Theme`.

### How do I report a bug?

> Please open an issue on [GitHub](https://github.com/Nsfr750/STL_GCode/issues) with detailed steps to reproduce the problem.

### Is there a command-line interface?

> Yes! Run `python main.py --help` to see available command-line options.

---

## Additional Resources

- [API Documentation](api.md)
- [GitHub Repository](https://github.com/Nsfr750/STL_GCode)
