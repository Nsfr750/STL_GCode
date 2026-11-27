# Contributing to STL to GCode Converter

Thank you for your interest in contributing to STL to GCode Converter!
We appreciate your time and effort in helping us improve this project.

## 📋 Table of Contents

- [Code of Conduct](#-code-of-conduct)
- [Getting Started](#-getting-started)
- [Development Workflow](#-development-workflow)
- [Code Style](#-code-style)
- [Testing](#-testing)
- [Pull Request Process](#-pull-request-process)
- [Reporting Bugs](#-reporting-bugs)
- [Feature Requests](#-feature-requests)
- [Documentation](#-documentation)
- [License](#-license)

## 👥 Code of Conduct

This project adheres to the
[Contributor Covenant](https://www.contributor-covenant.org/).
By participating, you are expected to uphold this code.

## 🚀 Getting Started

1. **Fork the repository** on GitHub

2. **Clone your fork** locally:

   ```bash
   git clone https://github.com/your-username/STL_GCode.git
   cd STL_GCode
   ```

3. **Set up the development environment**:

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   pip install -r requirements-dev.txt
   ```

## 🔄 Development Workflow

1. **Create a new branch** for your changes:

   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b bugfix/description-of-fix
   ```

2. **Make your changes** following the code style guidelines

3. **Run tests** to ensure nothing is broken:

   ```bash
   pytest tests/
   ```

4. **Commit your changes** with a clear and descriptive message:

   ```bash
   git commit -m "Add new feature: brief description"
   ```

5. **Push your changes** to your fork:

   ```bash
   git push origin your-branch-name
   ```

6. **Open a Pull Request** against the `main` branch

## 🎨 Code Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) for Python code
- Use type hints for all new code
- Document all public functions and classes with docstrings
- Keep lines under 88 characters (Black's default)
- Use `snake_case` for variables and functions, `PascalCase` for classes

We use the following tools to maintain code quality:

- **Black** for code formatting
- **Flake8** for linting
- **Mypy** for static type checking

## 🧪 Testing

- Write tests for all new features and bug fixes
- Ensure all tests pass before submitting a PR
- Update tests when fixing bugs or changing functionality

## 🔄 Pull Request Process

1. Ensure your code follows the project's style guidelines
2. Update the documentation if necessary
3. Add or update tests as needed
4. Ensure the test suite passes
5. Update CHANGELOG.md with a brief description of your changes
6. Submit the PR with a clear title and description

## 🐛 Reporting Bugs

1. Check if the bug has already been reported in the
   [Issues](https://github.com/Nsfr750/STL_GCode/issues) section
2. If not, create a new issue with:
   - A clear, descriptive title
   - Steps to reproduce the issue
   - Expected vs. actual behavior
   - Screenshots if applicable
   - System information (OS, Python version, etc.)

## ✨ Feature Requests

1. Check if the feature has already been requested
2. Create a new issue with:
   - A clear, descriptive title
   - A detailed description of the feature
   - The motivation behind the request
   - Any relevant examples or references

## 📚 Documentation

- Update relevant documentation when adding new features or changing behavior
- Follow the existing documentation style
- Add docstrings to all new functions and classes

## 📄 License

By contributing to this project, you agree that your contributions
will be licensed under its GPLv3 license.

---

Thank you for contributing! Your help is greatly appreciated. 💙
