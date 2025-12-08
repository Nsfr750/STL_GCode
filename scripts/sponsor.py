"""
Sponsor dialog for the STL to G-Code application.
"""

from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QHBoxLayout,
    QTextBrowser,
    QWidget,
    QSizePolicy,
    QApplication,
    QGridLayout,
    QInputDialog,
    QMessageBox,
)
from PyQt6.QtCore import Qt, QUrl, QSize, QBuffer, QTimer
from PyQt6.QtGui import QDesktopServices, QPixmap, QPalette, QColor, QIcon, QImage

from typing import Optional

import webbrowser
import os
import io
import qrcode
from wand.image import Image as WandImage


class SponsorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(500, 400)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setWindowTitle("Support Development")

        # Initialize UI
        self.setup_ui()

    def copy_monero_address(self):
        """Copy Monero address to clipboard and show feedback."""
        clipboard = QApplication.clipboard()
        clipboard.setText(self.monero_address)
        
        # Show feedback
        original_text = self.copy_btn.text()
        self.copy_btn.setText("Copied!")
        QTimer.singleShot(2000, lambda: self.copy_btn.setText(original_text))
    
    def setup_ui(self):
        """Initialize the UI components."""
        layout = QVBoxLayout(self)

        # Title
        self.title_label = QLabel("STL to G-Code Converter")
        self.title_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; margin-bottom: 20px;"
        )
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)

        # Message
        self.message_label = QLabel(
            "Thank you for considering supporting the development of STL to G-Code Converter.\n\n"
            "Your support helps ensure the continued development and improvement of this software."
        )
        self.message_label.setWordWrap(True)
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.message_label)

        # Create a container widget for the grid layout
        grid_container = QWidget()
        grid = QGridLayout(grid_container)

        # GitHub button
        self.github_btn = QPushButton("Sponsor on GitHub")
        self.github_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.github_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #1a73e8;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1557b0;
            }
        """
        )
        self.github_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(
                QUrl("https://github.com/sponsors/Nsfr750")
            )
        )

        # PayPal button
        self.paypal_btn = QPushButton("Donate with PayPal")
        self.paypal_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.paypal_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #0070ba;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                margin-top: 10px;
            }
            QPushButton:hover {
                background-color: #005ea6;
            }
            QPushButton:pressed {
                background-color: #004c8c;
            }
        """
        )
        self.paypal_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(
                QUrl("https://www.paypal.me/3dmega")
            )
        )

        # Monero
        monero_address = "47Jc6MC47WJVFhiQFYwHyBNQP5BEsjUPG6tc8R37FwcTY8K5Y3LvFzveSXoGiaDQSxDrnCUBJ5WBj6Fgmsfix8VPD4w3gXF"
        monero_label = "XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR XMR "
        self.monero_label = QLabel("Monero (XMR):")
        
        # Create a container for the address and copy button
        address_container = QWidget()
        address_layout = QHBoxLayout(address_container)
        address_layout.setContentsMargins(0, 0, 0, 0)
        address_layout.setSpacing(5)
        
        # Monero address label
        monero_address_label = QLabel(monero_label)
        monero_address_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        monero_address_label.setStyleSheet(
            """
            QLabel {
                font-family: monospace;
                background-color: #2a2a2a;
                padding: 5px;
                border-radius: 3px;
                border: 1px solid #444;
                color: #f0f0f0;
                min-width: 200px;
            }
        """
        )
        
        # Copy button
        self.copy_btn = QPushButton("Copy")
        self.copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #4a4a4a;
                color: #f0f0f0;
                border: 1px solid #666;
                border-radius: 3px;
                padding: 5px 10px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #5a5a5a;
            }
            QPushButton:pressed {
                background-color: #3a3a3a;
            }
        """
        )
        self.copy_btn.clicked.connect(self.copy_monero_address)
        
        # Add widgets to the address container
        address_layout.addWidget(monero_address_label, 1)
        address_layout.addWidget(self.copy_btn)
        address_layout.setStretch(0, 1)

        # Generate QR Code
        try:
            # Create QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(f"monero:{monero_address}")
            qr.make(fit=True)

            # Generate QR code image
            qr_img = qr.make_image(
                fill_color="#4a9cff", back_color="#2a2a2a"
            )  # Changed to solid background

            # Convert to QPixmap directly using PIL
            qr_img = qr_img.convert("RGBA")
            data = qr_img.tobytes("raw", "RGBA")
            qimage = QImage(
                data, qr_img.size[0], qr_img.size[1], QImage.Format.Format_RGBA8888
            )
            pixmap = QPixmap.fromImage(qimage)

            # Scale the pixmap
            pixmap = pixmap.scaled(
                200,
                200,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

            # Create and configure the QR code label
            self.qr_label = QLabel()
            self.qr_label.setPixmap(pixmap)
            self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.qr_label.setToolTip("Scan to donate XMR")

            # Add some styling to make it more visible
            self.qr_label.setStyleSheet(
                """
                QLabel {
                    background-color: #2a2a2a;
                    border: 1px solid #444;
                    border-radius: 5px;
                    padding: 10px;
                }
            """
            )

        except Exception as e:
            print(f"Error generating QR code: {e}")
            self.qr_label = QLabel("Error generating QR code")
            self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.qr_label.setStyleSheet("color: #ff4444; font-weight: bold;")

        # Add widgets to grid
        grid.addWidget(
            QLabel("<h3>Ways to Support</h3>"), 0, 0, 1, 2
        )
        grid.addWidget(self.github_btn, 1, 0, 1, 2)
        grid.addWidget(self.paypal_btn, 2, 0, 1, 2)
        grid.addWidget(self.monero_label, 3, 0, 1, 2)
        grid.addWidget(address_container, 4, 0, 1, 2)

        # Add QR code to the grid if it was created
        if hasattr(self, "qr_label") and self.qr_label is not None:
            # Create a container widget for the QR code with proper alignment
            qr_container = QWidget()
            qr_layout = QVBoxLayout(qr_container)
            qr_layout.addWidget(self.qr_label, 0, Qt.AlignmentFlag.AlignCenter)
            qr_layout.setContentsMargins(10, 10, 10, 10)

            # Add the container to the grid, spanning 5 rows (from 0 to 4)
            grid.addWidget(qr_container, 0, 2, 5, 1)

        # Add some spacing
        grid.setSpacing(10)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        # Add grid container to layout
        layout.addWidget(grid_container)

        # Other ways to help
        other_help = QTextBrowser()
        other_help.setOpenExternalLinks(True)
        other_help.setHtml(
            "<h3>Other Ways to Help</h3>"
            "<ul>"
            "<li>Star on GitHub <a href=\"https://github.com/Nsfr750/STL_GCode\">GitHub</a></li>"
            "<li>Report bugs</li>"
            "<li>Share with others</li>"
            "</ul>"
        )
        other_help.setMaximumHeight(150)
        other_help.setStyleSheet(
            """
            QTextBrowser {
                background-color: #2a2a2a;
                border: 1px solid #444;
                border-radius: 4px;
                color: #f0f0f0;
            }
            a { color: #4a9cff; }
        """
        )
        layout.addWidget(other_help)

        # Button layout
        button_layout = QHBoxLayout()

        # Close button
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)
        self.close_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """
        )

        button_layout.addWidget(self.close_btn)
        layout.addLayout(button_layout)

        # Apply dark theme
        self.apply_dark_theme()

    def apply_dark_theme(self):
        """Apply dark theme to the dialog."""
        # Set dark palette
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.Base, QColor(35, 35, 35))
        dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
        dark_palette.setColor(QPalette.ColorRole.Link, QColor(74, 156, 255))
        dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(74, 156, 255))
        dark_palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)

        self.setPalette(dark_palette)

        # Set style sheet
        self.setStyleSheet(
            """
            QDialog {
                background-color: #2d2d2d;
            }
            QLabel {
                color: #f0f0f0;
            }
            QPushButton {
                background-color: #3a3a3a;
                color: #f0f0f0;
                border: 1px solid #555;
                padding: 8px 16px;
                border-radius: 4px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #4a4a4a;
                border: 1px solid #777;
            }
            QPushButton:pressed {
                background-color: #2a2a2a;
            }
            QTextBrowser {
                background-color: #2a2a2a;
                border: 1px solid #444;
                border-radius: 4px;
                color: #f0f0f0;
            }
            a {
                color: #4a9cff;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
        """
        )

    def open_donation_link(self):
        """Open donation link in default web browser."""
        QDesktopServices.openUrl(QUrl("https://github.com/sponsors/Nsfr750"))

    def open_paypal_link(self):
        """Open PayPal link in default web browser."""
        QDesktopServices.openUrl(QUrl("https://paypal.me/3dmega"))

    def copy_to_clipboard(self, text):
        """Copy text to clipboard and show a tooltip."""
        clipboard = QApplication.clipboard()
        clipboard.setText(text)

        # Show a temporary tooltip
        button = self.sender()
        if button:
            original_text = button.text()
            button.setText(self.translate("copied"))
            button.setStyleSheet(button.styleSheet() + "background-color: #4CAF50;")

            # Reset button text after 2 seconds
            QTimer.singleShot(2000, lambda: self.reset_button(button, original_text))

    def reset_button(self, button, text):
        """Reset button text and style."""
        button.setText(text)
        button.setStyleSheet(
            """
            QPushButton {
                background-color: #F26822;
                color: white;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                margin-right: 10px;
            }
            QPushButton:hover {
                background-color: #D45B1D;
            }
        """
        )
