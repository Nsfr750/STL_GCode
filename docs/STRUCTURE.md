# Project Structure

```text
STL_GCode/
│
├── assets/                 # Static assets (images, icons, etc.)
├── config/                 # Configuration files
├── docs/                   # Documentation files
│   ├── API.md             # API documentation
│   ├── CONTRIBUTING.md    # Contribution guidelines
│   ├── DEVELOPMENT.md     # Development setup and guidelines
│   ├── INDEX.md           # Main documentation index
│   ├── ROADMAP.md         # Project roadmap
│   ├── SECURITY.md        # Security policy
│   ├── STRUCTURE.md       # This file - Project structure documentation
│   └── USAGE.md           # User guide
│
├── install-scripts/       # Installation and setup scripts
├── logs/                  # Application logs
├── scripts/               # Main Python package
│   ├── __init__.py
│   ├── about.py          # About dialog implementation
│   ├── config.py         # Configuration management
│   ├── gcode_editor.py   # G-code editor functionality
│   ├── gcode_generator.py # G-code generation logic
│   ├── language_manager.py # Internationalization support
│   ├── logger.py         # Logging configuration
│   ├── menu.py           # Application menu
│   ├── model_processor.py # 3D model processing
│   ├── settings.py       # Application settings
│   ├── stl_loader.py     # STL file loading functionality
│   ├── theme.py          # UI theming
│   ├── ui_qt.py          # Main Qt-based UI implementation
│   ├── updates.py        # Update checking functionality
│   └── utils.py          # Utility functions
│
├── STL/                  # STL model files (sample or default models)
├── tests/                # Test files
├── venv/                 # Virtual environment (ignored in version control)
│
├── .gitattributes        # Git attributes
├── .gitignore           # Git ignore rules
├── CHANGELOG.md         # Version history
├── LICENSE              # License information
├── main.py              # Application entry point
├── README.md            # Project README
├── requirements.txt     # Python dependencies
└── TO_DO.md            # Development TODO list
```

## Key Components

### Core Application

- `main.py`: Entry point that initializes and runs the application
- `scripts/ui_qt.py`: Main Qt-based user interface implementation
- `scripts/model_processor.py`: Handles 3D model processing and G-code generation
- `scripts/settings.py`: Manages application settings and preferences

### UI Components

- `scripts/menu.py`: Application menu structure and actions
- `scripts/gcode_editor.py`: G-code editing functionality
- `scripts/theme.py`: UI theming and styling

### Core Functionality

- `scripts/stl_loader.py`: Handles loading and parsing STL files
- `scripts/gcode_generator.py`: Converts 3D models to G-code
- `scripts/config.py`: Configuration management

### Utilities

- `scripts/logger.py`: Logging configuration and utilities
- `scripts/updates.py`: Handles application updates
- `scripts/language_manager.py`: Internationalization support
- `scripts/utils.py`: Common utility functions

## Dependencies

Key dependencies are listed in `requirements.txt` and include:

- PyQt6: For the GUI
- numpy, scipy: For numerical computations
- numpy-stl: For STL file handling
- matplotlib: For 3D visualization
- wand: For image processing
- requests: For HTTP requests (e.g., update checking)

## Development

- `tests/`: Contains unit and integration tests
- `docs/`: Comprehensive documentation
- `install-scripts/`: Helper scripts for setup and deployment

## Build and Run

1. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # On Windows
   source venv/bin/activate  # On Unix/macOS
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:

   ```bash
   python main.py
   ```

## Contributing

Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines
on how to contribute to this project.
