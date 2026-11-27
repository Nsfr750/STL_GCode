# Roadmap

## Overview

This roadmap outlines the future development plans for the STL to G-Code Converter project. The project is currently at version 2.2.0 with working STL visualization, advanced G-code optimization and non-planar slicing capabilities.

## Current Status (v2.2.0)

### ✅ Completed Features

- **STL Loading**: Memory-efficient progressive loading for large STL files
- **3D Visualization**: Interactive 3D view with proper aspect ratio, camera controls and preset views
- **G-code Generation**: G-code generation from STL models with adaptive layer heights
- **G-code Optimization**: 2-opt travel ordering, path simplification, collinear merging, arc fitting, volumetric flow limiting, coasting/wipe, seam positioning, gyroid infill
- **Non-Planar Slicing**: Curved top-surface layers that follow the model geometry
- **Project Files**: `.stlproj` projects storing settings, STL path and G-code
- **Settings Manager**: Named profiles plus settings import/export
- **G-code Version Control**: Timestamped snapshots, restore and diff for saved G-code
- **Multi-language Support**: Internationalization with language manager
- **Progressive Loading**: Chunked loading for better responsiveness
- **Memory Optimization**: Optimized memory usage for large models
- **Documentation**: Comprehensive README, CHANGELOG, and inline documentation

### 🔧 Recently Fixed

- STL model visibility issues in 3D view
- Aspect ratio and camera positioning problems
- Debug logging for troubleshooting visualization pipeline

## Releases

### Version 2.2.0 - Advanced Features ✅ Released 2026-11-27

## Upcoming Releases

#### 🚀 Advanced G-code Features

- **G-code Optimization Algorithms**
  - Tool path optimization
  - Layer height optimization
  - Print speed optimization
  - Material usage optimization

- **Non-planar Slicing**
  - Curved layer slicing support
  - Variable layer height
  - Adaptive slicing based on geometry

#### 🎨 User Experience Improvements

- **Settings Manager**
  - Comprehensive settings interface
  - Profile management for different printers/materials
  - Import/export settings

- **Plugin System**
  - Extensible architecture for custom plugins
  - Plugin API documentation
  - Community plugin repository

- **Enhanced Controls**
  - Additional keyboard shortcuts
  - Improved 3D view navigation
  - Touch/gesture support for tablets

#### 📁 Project Management

- **Project Files**
  - Save complete project state
  - Include STL, settings, and generated G-code
  - Project templates for common use cases

### Version 2.3.0 - Professional Features

#### 🔧 Advanced Manufacturing

- **Multi-material Support**
  - Dual extruder support
  - Material change instructions
  - Color mixing capabilities

- **Advanced Slicing**
  - Support structure generation
  - Infill pattern optimization
  - Shell thickness control

#### 🌐 Integration Features

- **CAD Software Integration**
  - Direct import from popular CAD formats
  - Plugin for Fusion 360, SolidWorks, etc.
  - Real-time synchronization

- **Printer Management**
  - Multiple printer profiles
  - Direct printer communication
  - Print job monitoring

### Version 3.0.0 - Next Generation

#### 🤖 AI-Powered Features

- **Intelligent Orientation**
  - Automatic optimal part orientation
  - Strength analysis-based positioning
  - Print time minimization

- **Predictive Analysis**
  - Print success prediction
  - Error detection and prevention
  - Quality estimation

#### ☁️ Cloud Integration

- **Cloud Slicing**
  - Online slicing service
  - Distributed processing for large files
  - Mobile app integration

## Technical Debt & Maintenance

### 🛠️ Code Quality

- [ ] Refactor legacy code sections
- [ ] Improve test coverage (target: 90%+)
- [ ] Performance profiling and optimization
- [ ] Security audit and hardening

### 📚 Documentation

- [ ] API documentation generation
- [ ] Video tutorials creation
- [ ] Community contribution guidelines
- [ ] Troubleshooting guide expansion

## Timeline

### Q1 2025 (v2.2.0)

- G-code optimization algorithms
- Settings manager implementation
- Plugin system foundation

### Q2 2025 (v2.3.0)

- Multi-material support
- Advanced slicing features
- CAD software integrations

### Q3 2025 (v2.4.0)

- Printer management system
- Cloud services integration
- Mobile companion app

### Q4 2025 (v3.0.0)

- AI-powered features
- Predictive analysis
- Next-generation UI/UX

## Community & Contributions

### 🤝 How to Contribute

- Bug reports and feature requests on GitHub
- Code contributions following contribution guidelines
- Documentation improvements
- Plugin development

### 🎯 Priority Areas

1. **User Experience**: Making the software more intuitive
2. **Performance**: Handling larger STL files efficiently
3. **Compatibility**: Supporting more printers and formats
4. **Reliability**: Robust error handling and recovery

## Dependencies & Infrastructure

### 📦 Technical Stack Updates

- [ ] Upgrade to latest PyQt6
- [ ] Migrate to Python 3.12+ features
- [ ] Update matplotlib for better 3D performance
- [ ] Evaluate alternative 3D engines (Open3D, VTK)

### 🏗️ Build & Distribution

- [ ] Automated CI/CD pipeline
- [ ] Cross-platform packaging
- [ ] Automatic update system
- [ ] Docker containerization

## Security & Compliance

### 🔒 Security Enhancements

- [ ] Input validation for STL files
- [ ] Secure G-code generation
- [ ] User data protection
- [ ] Code signing for distributions

### 📋 Compliance

- [ ] GPL v3 compliance audit
- [ ] Privacy policy implementation
- [ ] Accessibility improvements
- [ ] International standards compliance

---

**Note**: This roadmap is a living document and will be updated based on user feedback, technical constraints, and community contributions. Priority may shift based on real-world usage and requirements.

For the most up-to-date information, please check the project's GitHub repository and release notes.
