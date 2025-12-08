# STL to GCode Converter

A powerful Python application for converting STL files to G-code, designed for 3D printing and CNC machining. The application features a modern GUI built with **PyQt6**, numpy-stl for STL file processing, and matplotlib for high-quality 3D visualization. The application uses **Wand** (based on ImageMagick) for all image processing needs, providing a robust and efficient alternative to PIL/Pillow.

![Screenshot of the Application](assets/screenshot.png)

## 🚀 Key Features

### 🖥️ Modern User Interface

- Built with PyQt6 for a native look and feel
- **Wand (ImageMagick) for all image processing needs** - No PIL/Pillow dependency
- Dark theme with customizable styles
- Dockable panels for flexible workspace
- Responsive design that works on different screen sizes
- High DPI display support
- Comprehensive keyboard shortcuts

### 🔄 Automatic Updates

- Built-in update checker that notifies you of new versions
- Seamless GitHub integration for version checking
- Configuration stored in `config/updates.json`
- Automatic version detection from project files

### 📚 Documentation

- Built-in markdown documentation viewer
- Accessible via Help menu or F1 key
- Support for multiple documentation files
- Multi-language support

### 🛠️ Advanced Features

- Progressive STL loading for large files
- G-code preview with layer navigation
- Custom printer profiles
- Save/load print settings
- Support for multiple 3D printer firmwares

### 📂 File Management

- Open and manage STL files
- Recent files menu for quick access
- File list display with status
- Support for multiple file formats
- Drag and drop support
- Auto-save functionality

### 🔍 3D Visualization & Simulation

- Interactive 3D preview with rotation and zoom
- G-code simulation with toolpath visualization
- Real-time simulation controls (play/pause/stop)
- Layer-by-layer simulation
- Simulation speed control
- Auto-scaling to fit models
- High-quality rendering with shading
- Multiple view angles
- Matplotlib integration with custom toolbar

### 📝 G-code Editing & Validation

- Built-in G-code editor with syntax highlighting
- Real-time syntax checking
- Printer compatibility validation
- Safety checks for temperatures and feedrates
- Support for custom start/end G-code
- G-code optimization algorithms
- Toolpath visualization
- Multiple view modes for G-code simulation
- Export simulation results

### 📊 Logging & Debugging

- Comprehensive logging system
- Logs stored in `stl_to_gcode-AAAA-MM-DD.log
- Log level configuration
- Built-in log viewer
- Debug information for troubleshooting

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git (for development)

### Installation Steps

1. **Clone the repository**

   ```bash
   git clone https://github.com/Nsfr750/STL_GCode.git
   cd STL_GCode
   ```

2. **Create and activate a virtual environment** (recommended)

   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   > **Note:** This application uses **Wand** (based on ImageMagick) for all image processing.
   > - On Windows, you may need to install ImageMagick manually from [ImageMagick's official website](https://imagemagick.org/script/download.php)
   > - On macOS: `brew install imagemagick`
   > - On Ubuntu/Debian: `sudo apt-get install libmagickwand-dev`
   > - On Fedora: `sudo dnf install ImageMagick-devel`

4. **Run the application**

   ```bash
   python main.py
   ```

## 🖼️ Image Processing with Wand

This application uses **Wand** (based on ImageMagick) for all image processing needs instead of PIL/Pillow. Key benefits include:

- **Better performance** for complex image operations
- **Wider format support** through ImageMagick's extensive codec support
- **More consistent behavior** across different platforms
- **No PIL/Pillow dependency** - reducing potential conflicts and security vulnerabilities

### Using Wand in Your Code

If you're contributing to this project, please use Wand for all image processing. Example usage:

```python
from wand.image import Image

# Open an image
with Image(filename='input.png') as img:
    # Resize
    img.resize(320, 240)
    # Apply effects
    img.rotate(90)
    # Save the result
    img.save(filename='output.png')
```

## 🛠️ Development

### Building from Source

1. **Clone the repository**

   ```bash
   git clone https://github.com/Nsfr750/STL_GCode.git
   cd STL_GCode
   ```

2. **Set up development environment**

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements-dev.txt
   ```

3. **Run tests**

   ```bash
   pytest tests/
   ```

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guidelines](docs/CONTRIBUTING.md) for details on how to contribute to this project.

## 📄 License

This project is licensed under the GPLv3 License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support, please open an issue in the [GitHub repository](https://github.com/Nsfr750/STL_GCode/issues)

## 📜 Changelog

See [CHANGELOG.md](CHANGELOG.md) for a complete list of changes.
