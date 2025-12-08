"""
Help system for STL to G-Code Converter.

This module provides a help system that supports multiple languages.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QTextBrowser, QPushButton, 
                           QHBoxLayout, QTabWidget, QWidget, QMessageBox, QDialogButtonBox)
from PyQt6.QtCore import Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QIcon
import os
from pathlib import Path
from scripts.logger import get_logger

logger = get_logger(__name__)

class HelpDialog(QDialog):
    """A dialog displaying help information for the application."""
    
    def __init__(self, parent=None):
        """Initialize the help dialog."""
        super().__init__(parent)
        
        self.setWindowTitle("Help - STL to G-Code Converter")
        self.setMinimumSize(900, 700)
        
        # Set window properties
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)
        
        # Set application icon if available
        icon_path = Path("assets/icon.png")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        
        # Create main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        
        # Add tabs
        self.tabs = {}
        tab_ids = ['welcome', 'getting_started', 'features', 'shortcuts', 'support']
        for tab_id in tab_ids:
            self._add_tab(tab_id)
        
        # Add tab widget to main layout
        main_layout.addWidget(self.tab_widget, 1)
        
        # Add close button
        button_box = QHBoxLayout()
        button_box.addStretch()
        
        # Add close button
        self.close_button = QPushButton()
        self.close_button.clicked.connect(self.accept)
        button_box.addWidget(self.close_button)
        
        main_layout.addLayout(button_box)
        self.setLayout(main_layout)
        
# Set initial UI text
        self.setWindowTitle("Help - STL to G-Code Converter")
        self.close_button.setText("Close")
        
        # Initialize tab titles
        tab_titles = {
            'welcome': 'Welcome',
            'getting_started': 'Getting Started',
            'features': 'Features',
            'shortcuts': 'Keyboard Shortcuts',
            'support': 'Support'
        }
        
        # Set tab titles
        for tab_id, content in self.tabs.items():
            tab_index = self.tab_widget.indexOf(content)
            if tab_index >= 0:
                self.tab_widget.setTabText(tab_index, tab_titles.get(tab_id, tab_id.replace('_', ' ').title()))
        
        # Update tab content
        for tab_id in self.tabs:
            self._update_tab_content(tab_id)
    
    def translate(self, key: str, **kwargs) -> str:
        """Return hardcoded English strings for the given key."""
        # Tab titles
        if key == "help.welcome.tab_title":
            return "Welcome"
        elif key == "help.getting_started.tab_title":
            return "Getting Started"
        elif key == "help.features.tab_title":
            return "Features"
        elif key == "help.shortcuts.tab_title":
            return "Keyboard Shortcuts"
        elif key == "help.support.tab_title":
            return "Support"
        
        # Common buttons
        if key == "common.buttons.close":
            return "Close"
            
        # Default fallback
        return key
    
    def _add_tab(self, tab_id: str):
        """Add a tab with the given ID to the tab widget."""
        content = QTextBrowser()
        content.setOpenExternalLinks(True)
        content.setStyleSheet("""
            QTextBrowser {
                background-color: #f9f9f9;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 10px;
            }
            a { color: #0066cc; text-decoration: none; }
            a:hover { text-decoration: underline; }
            h1, h2, h3, h4, h5, h6 { color: #333; }
            .note {
                background-color: #e7f4ff;
                border-left: 4px solid #0066cc;
                padding: 10px;
                margin: 10px 0;
                border-radius: 0 4px 4px 0;
            }
            code {
                background-color: #f0f0f0;
                padding: 2px 4px;
                border-radius: 3px;
                font-family: monospace;
            }
        """)
        
        self.tabs[tab_id] = content
        self.tab_widget.addTab(content, self.translate(f"help.{tab_id}.tab_title"))
        self._update_tab_content(tab_id)
    
    def _update_tab_content(self, tab_id: str):
        """Update the content of a tab."""
        if tab_id not in self.tabs:
            return
            
        content = self.tabs[tab_id]
        
        # Default content if no translation is found
        html_content = ""
        
        if tab_id == 'welcome':
            html_content = """
            <h1>Welcome to STL to G-Code Converter</h1>
            <p>Thank you for using the STL to G-Code Converter. This application allows you to convert 3D STL models 
            into G-code for 3D printing or CNC machining.</p>
            
            <div class="note">
                <strong>Note:</strong> This is an open-source application. If you find it useful, please consider 
                supporting the project on <a href="https://github.com/Nsfr750/STL_GCode">GitHub</a>.
            </div>
            
            <h2>Quick Start</h2>
            <ol>
                <li>Click <strong>File &gt; Open</strong> to load an STL file</li>
                <li>Adjust the settings in the right panel as needed</li>
                <li>Click <strong>Generate G-Code</strong> to convert your model</li>
                <li>Save the generated G-code to your computer or send it directly to your 3D printer</li>
            </ol>
            
            <h2>Features</h2>
            <ul>
                <li>Supports both ASCII and binary STL files</li>
                <li>Configurable print settings (layer height, infill, speed, etc.)</li>
                <li>3D preview of the model and toolpaths</li>
                <li>Support for multiple extruders</li>
                <li>Customizable start and end G-code</li>
            </ul>
            """
            
        elif tab_id == 'getting_started':
            html_content = """
            <h1>Getting Started</h1>
            
            <h2>Loading an STL File</h2>
            <p>To get started, you'll need an STL file of the 3D model you want to print. You can load a file by:</p>
            <ol>
                <li>Clicking <strong>File &gt; Open</strong> or pressing <code>Ctrl+O</code></li>
                <li>Navigating to your STL file and selecting it</li>
                <li>Clicking <strong>Open</strong></li>
            </ol>
            
            <h2>Configuring Print Settings</h2>
            <p>Before generating G-code, you should configure your print settings:</p>
            <ul>
                <li><strong>Layer Height:</strong> The height of each layer in millimeters</li>
                <li><strong>Infill Density:</strong> The percentage of infill (0-100%)</li>
                <li><strong>Print Speed:</strong> The speed of the print head in mm/s</li>
                <li><strong>Temperature:</strong> The temperature of the hotend and bed</li>
            </ul>
            
            <h2>Generating G-code</h2>
            <p>Once your settings are configured, click the <strong>Generate G-code</strong> button to start the conversion process.</p>
            <p>When complete, you can save the G-code to your computer or send it directly to your 3D printer.</p>
            
            <div class="tip">
                <strong>Tip:</strong> You can preview the toolpaths in the 3D view before printing.
            </div>
            """
            
        elif tab_id == 'features':
            html_content = """
            <h1>Features</h1>
            
            <h2>Model Processing</h2>
            <ul>
                <li>Import STL files (both ASCII and binary)</li>
                <li>3D model visualization with rotation, pan, and zoom</li>
                <li>Model scaling, rotation, and mirroring</li>
                <li>Support for multiple objects</li>
            </ul>
            
            <h2>Print Settings</h2>
            <ul>
                <li>Layer height adjustment</li>
                <li>Infill patterns and density control</li>
                <li>Support structures</li>
                <li>Brim and raft options</li>
                <li>Multiple shell/perimeter settings</li>
            </ul>
            
            <h2>G-code Generation</h2>
            <ul>
                <li>Customizable start/end G-code</li>
                <li>Support for multiple extruders</li>
                <li>Temperature control</li>
                <li>Retraction settings</li>
                <li>Cooling settings</li>
            </ul>
            
            <h2>Preview & Analysis</h2>
            <ul>
                <li>3D preview of toolpaths</li>
                <li>Layer-by-layer visualization</n                <li>Print time estimation</li>
                <li>Filament usage calculation</li>
            </ul>
            """
            
        elif tab_id == 'shortcuts':
            html_content = """
            <h1>Keyboard Shortcuts</h1>
            
            <h2>File Operations</h2>
            <table border="0" cellspacing="0" cellpadding="5" width="100%">
                <tr><td width="200"><strong>Ctrl + O</strong></td><td>Open STL file</td></tr>
                <tr><td><strong>Ctrl + S</strong></td><td>Save G-code</td></tr>
                <tr><td><strong>Ctrl + Q</strong></td><td>Quit application</td></tr>
                <tr><td><strong>Ctrl + P</strong></td><td>Print settings</td></tr>
            </table>
            
            <h2>View Controls</h2>
            <table border="0" cellspacing="0" cellpadding="5" width="100%">
                <tr><td width="200"><strong>Left Mouse Drag</strong></td><td>Rotate view</td></tr>
                <tr><td><strong>Right Mouse Drag</strong></td><td>Pan view</td></tr>
                <tr><td><strong>Mouse Wheel</strong></td><td>Zoom in/out</td></tr>
                <tr><td><strong>R</strong></td><td>Reset view</td></tr>
                <tr><td><strong>F</strong></td><td>Fit view to model</td></tr>
            </table>
            
            <h2>Editing</h2>
            <table border="0" cellspacing="0" cellpadding="5" width="100%">
                <tr><td width="200"><strong>Delete</strong></td><td>Delete selected object</td></tr>
                <tr><td><strong>Ctrl + Z</strong></td><td>Undo</td></tr>
                <tr><td><strong>Ctrl + Y</strong></td><td>Redo</td></tr>
                <tr><td><strong>Ctrl + C</strong></td><td>Copy</td></tr>
                <tr><td><strong>Ctrl + V</strong></td><td>Paste</td></tr>
            </table>
            """
            
        elif tab_id == 'support':
            html_content = """
            <h1>Support</h1>
            
            <h2>Documentation</h2>
            <p>For detailed documentation, please visit our 
            <a href="https://github.com/Nsfr750/STL_GCode/wiki">GitHub Wiki</a>.</p>
            
            <h2>Reporting Issues</h2>
            <p>If you encounter any issues or have feature requests, please file an issue on our 
            <a href="https://github.com/Nsfr750/STL_GCode/issues">GitHub Issues</a> page.</p>
            
            <h2>Community Support</h2>
            <p>For community support and discussions, you can:</p>
            <ul>
                <li>Post on our <a href="https://github.com/Nsfr750/STL_GCode/discussions">GitHub Discussions</a></li>
                <li>Join our Discord server (coming soon)</li>
            </ul>
            
            <h2>Donate</h2>
            <p>If you find this software useful, please consider supporting its development:</p>
            <ul>
                <li><a href="https://github.com/sponsors/Nsfr750">GitHub Sponsors</a></li>
                <li>Monero: <code>47Jc6MC47WJVFhiQFYwHyBNQP5BEsjUPG6tc8R37FwcTY8K5Y3LvFzveSXoGiaDQSxDrnCUBJ5WBj6Fgmsfix8VPD4w3gXF</code></li>
            </ul>
            
            <div class="note">
                <strong>Note:</strong> This is an open-source project. Your contributions and feedback are greatly appreciated!
            </div>
            """
        
        # Add basic HTML structure with double curly braces to escape them in the format string
        html_template = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{ 
            font-family: 'Segoe UI', Arial, sans-serif; 
            line-height: 1.6; 
            color: #333;
            margin: 0;
            padding: 15px;
        }}
        h1, h2, h3, h4, h5, h6 {{ 
            color: #2c3e50; 
            margin-top: 1.5em;
        }}
        h1 {{ 
            font-size: 1.8em; 
            border-bottom: 1px solid #eee;
            padding-bottom: 0.3em;
        }}
        h2 {{ 
            font-size: 1.5em;
            border-bottom: 1px solid #f0f0f0;
            padding-bottom: 0.2em;
            margin-top: 1.8em;
        }}
        h3 {{ 
            font-size: 1.3em;
            margin-top: 1.5em;
        }}
        code {{ 
            background-color: #f5f5f5; 
            padding: 2px 5px; 
            border-radius: 3px; 
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 0.9em;
        }}
        pre {{
            background-color: #f5f5f5;
            padding: 10px;
            border-radius: 3px;
            overflow-x: auto;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 0.9em;
            line-height: 1.4;
        }}
        .note {{
            background-color: #e7f4ff;
            border-left: 4px solid #0066cc;
            padding: 12px 15px;
            margin: 20px 0;
            border-radius: 0 4px 4px 0;
        }}
        .warning {{
            background-color: #fff3e0;
            border-left: 4px solid #ff9800;
            padding: 12px 15px;
            margin: 20px 0;
            border-radius: 0 4px 4px 0;
        }}
        .tip {{
            background-color: #e8f5e9;
            border-left: 4px solid #4caf50;
            padding: 12px 15px;
            margin: 20px 0;
            border-radius: 0 4px 4px 0;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 8px 12px;
            text-align: left;
        }}
        th {{
            background-color: #f5f5f5;
        }}
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        a {{
            color: #0066cc;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        ul, ol {{
            padding-left: 25px;
        }}
        li {{
            margin-bottom: 8px;
        }}
    </style>
</head>
<body>
    {content}
</body>
</html>
            padding: 10px 15px;
            margin: 15px 0;
            border-radius: 0 4px 4px 0;
        }}
    </style>
</head>
<body>
    {content}
</body>
</html>"""
        # Format the template with the content
        # If no specific content was set, use a default message
        if not html_content:
            html_content = f"<h1>{tab_id.replace('_', ' ').title()}</h1><p>Help content for {tab_id} will be displayed here.</p>"
        
        # Format the HTML with the content
        html = html_template.format(content=html_content)
        content.setHtml(html)
    
    def retranslate_ui(self):
        """Update the UI with the current language."""
        self.setWindowTitle(self.translate("help.window_title"))
        self.close_button.setText(self.translate("common.buttons.close"))
        
        # Update tab titles and content
        for tab_id, content in self.tabs.items():
            tab_index = self.tab_widget.indexOf(content)
            if tab_index >= 0:
                # Use hardcoded tab titles
                tab_titles = {
                    'welcome': 'Welcome',
                    'getting_started': 'Getting Started',
                    'features': 'Features',
                    'shortcuts': 'Keyboard Shortcuts',
                    'support': 'Support'
                }
                title = tab_titles.get(tab_id, tab_id.replace('_', ' ').title())
                self.tab_widget.setTabText(tab_index, title)
            self._update_tab_content(tab_id)

def show_help(parent=None):
    """
    Show the help dialog.
    
    Args:
        parent: The parent widget
    """
    try:
        dialog = HelpDialog(parent=parent)
        dialog.exec()
    except Exception as e:
        logger.error(f"Error showing help dialog: {e}", exc_info=True)
        QMessageBox.critical(
            parent,
            "Error",
            f"Failed to display help: {str(e)}\n\nPlease check the logs for more details."
        )

if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    
    # Show the help dialog
    show_help()
    
    sys.exit(app.exec())
