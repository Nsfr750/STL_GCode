"""
Menu module for STL to GCode Converter.

This module handles the creation and management of the application's menu bar.
"""

from PyQt6.QtWidgets import QMenuBar, QMenu
from PyQt6.QtGui import QAction, QActionGroup
from PyQt6.QtCore import Qt
from scripts.logger import get_logger

logger = get_logger(__name__)


class MenuManager:
    """Manages the application's menu bar and actions."""

    def __init__(self, parent):
        """Initialize the menu manager with a parent widget."""
        self.parent = parent
        self.menubar = parent.menuBar()
        self.setup_menus()

    def setup_menus(self):
        """Set up the menu bar and all menus."""
        # File menu
        self.file_menu = self.menubar.addMenu("&File")

        # Open STL action
        self.open_stl_action = QAction("&Open STL...", self.parent)
        self.open_stl_action.setShortcut("Ctrl+O")
        self.open_stl_action.triggered.connect(self.parent.open_file)
        self.file_menu.addAction(self.open_stl_action)

        # Open G-code action
        self.open_gcode_action = QAction("Open &G-code...", self.parent)
        self.open_gcode_action.setShortcut("Ctrl+G")
        self.open_gcode_action.triggered.connect(self.parent.open_gcode_in_editor)
        self.file_menu.addAction(self.open_gcode_action)

        # Save G-code action
        self.save_gcode_action = QAction("&Save G-code...", self.parent)
        self.save_gcode_action.setShortcut("Ctrl+S")
        self.save_gcode_action.triggered.connect(lambda: self.parent.save_gcode())
        self.file_menu.addAction(self.save_gcode_action)

        # Separator
        self.file_menu.addSeparator()

        # Open Project action
        self.open_project_action = QAction("Open Pro&ject...", self.parent)
        self.open_project_action.setShortcut("Ctrl+Shift+O")
        self.open_project_action.triggered.connect(lambda: self.parent.open_project())
        self.file_menu.addAction(self.open_project_action)

        # Save Project action
        self.save_project_action = QAction("Save &Project...", self.parent)
        self.save_project_action.setShortcut("Ctrl+Shift+S")
        self.save_project_action.triggered.connect(lambda: self.parent.save_project())
        self.file_menu.addAction(self.save_project_action)

        # Separator
        self.file_menu.addSeparator()

        # Recent files submenu
        self.recent_files_menu = self.file_menu.addMenu("Recent Files")
        self.parent._update_recent_files_menu()

        # Separator
        self.file_menu.addSeparator()

        # Exit action
        exit_action = QAction("E&xit", self.parent)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.parent.close)
        self.file_menu.addAction(exit_action)

        # Edit menu
        edit_menu = self.menubar.addMenu("&Edit")

        # Settings action
        settings_action = QAction("&Settings...", self.parent)
        settings_action.setShortcut("Ctrl+,")
        settings_action.triggered.connect(self.parent.show_settings)
        edit_menu.addAction(settings_action)

        # View menu
        self.view_menu = self.menubar.addMenu("&View")

        # Toggle log viewer action
        toggle_log_action = QAction("Show &Log", self.parent, checkable=True)
        toggle_log_action.setShortcut("Ctrl+L")
        toggle_log_action.toggled.connect(self.parent.toggle_log_viewer)
        self.view_menu.addAction(toggle_log_action)

        # Toggle infill visibility action
        toggle_infill_menu_action = QAction("Toggle &Infill", self.parent)
        toggle_infill_menu_action.setShortcut("Ctrl+I")
        toggle_infill_menu_action.triggered.connect(
            lambda: getattr(self.parent, "toggle_infill_action", None)
            and self.parent.toggle_infill_action.toggle()
        )
        self.view_menu.addAction(toggle_infill_menu_action)

        # 3D view presets
        for label, key in (
            ("&Top View", "Ctrl+1"),
            ("&Front View", "Ctrl+2"),
            ("&Side View", "Ctrl+3"),
            ("&Isometric View", "Ctrl+4"),
            ("&Reset View", "Ctrl+R"),
        ):
            preset = QAction(label, self.parent)
            preset.setShortcut(key)
            preset.triggered.connect(
                lambda checked=False, name=label: self.parent.set_stl_view(name)
            )
            self.view_menu.addAction(preset)

        # No language selection menu

        # Help menu
        self.help_menu = self.menubar.addMenu("&Help")

        # Documentation action
        docs_action = QAction("&Documentation...", self.parent)
        docs_action.triggered.connect(self.parent.show_documentation)
        self.help_menu.addAction(docs_action)

        # About action
        self.about_action = QAction("&About...", self.parent)
        self.about_action.triggered.connect(lambda: self.parent.show_about())
        self.help_menu.addAction(self.about_action)

        # Help action
        self.help_action = QAction("&Help", self.parent)
        self.help_action.setShortcut("F1")
        self.help_action.triggered.connect(lambda: self.parent.show_help())
        self.help_menu.addAction(self.help_action)

        # Sponsor action
        self.sponsor_action = QAction("&Sponsor...", self.parent)
        self.sponsor_action.triggered.connect(lambda: self.parent.show_sponsor())
        self.help_menu.addAction(self.sponsor_action)

        # Check for updates action
        update_action = QAction("Check for &Updates...", self.parent)
        update_action.setShortcut("Ctrl+U")
        update_action.triggered.connect(lambda: self.parent.check_updates(True))
        self.help_menu.addAction(update_action)

        # Separator
        self.help_menu.addSeparator()

        logger.info("Menu bar initialized")

    # Language switching functionality removed
