"""
Proxy Dialog

Professional dialog for adding and editing proxy configurations with modern UI layout.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QTextEdit, QPushButton, QLabel, QComboBox, QCheckBox,
    QGroupBox, QMessageBox, QSpinBox, QScrollArea, QWidget, QGridLayout
)
from PyQt6.QtCore import Qt
from typing import Optional, Dict, Any

from gui.styles import (
    PRIMARY, BG_DARK, BG_MEDIUM, TEXT_PRIMARY, TEXT_SECONDARY,
    BORDER, BORDER_LIGHT, get_dialog_stylesheet, style_message_box
)
from database.db import Database
from utils.proxy_manager import ProxyManager, ProxyInfo, ProxyType


class ProxyDialog(QDialog):
    """Professional dialog for adding/editing proxy configurations."""
    
    def __init__(self, db: Database, proxy_id: Optional[int] = None, parent=None):
        super().__init__(parent)
        self.db = db
        self.proxy_id = proxy_id
        self.proxy_manager = ProxyManager()
        
        self.setWindowTitle("✏️ Edit Proxy" if proxy_id else "➕ Add New Proxy")
        self.setMinimumWidth(750)
        self.setMinimumHeight(700)
        self.setStyleSheet(get_dialog_stylesheet())
        
        self._init_ui()
        
        if proxy_id:
            self._load_proxy_data()
            
    def _init_ui(self):
        """Initialize the user interface with professional layout."""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # ======================
        # HEADER SECTION
        # ======================
        header = QWidget()
        header.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {BG_MEDIUM}, stop:1 rgba(99, 102, 241, 0.05));
            padding: 25px 30px;
            border-bottom: 2px solid {PRIMARY};
        """)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        
        title = QLabel("🌐 Proxy Configuration")
        title.setStyleSheet(f"""
            font-size: 26px;
            font-weight: bold;
            color: {TEXT_PRIMARY};
            margin: 0;
        """)
        header_layout.addWidget(title)
        
        subtitle = QLabel("Configure your proxy server settings • All fields with (*) are required")
        subtitle.setStyleSheet(f"""
            font-size: 13px;
            color: {TEXT_SECONDARY};
            margin: 0;
        """)
        header_layout.addWidget(subtitle)
        
        main_layout.addWidget(header)
        
        # ======================
        # SCROLLABLE CONTENT
        # ======================
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background: {BG_MEDIUM};
            }}
            QScrollBar:vertical {{
                background: {BG_MEDIUM};
                width: 12px;
                border-radius: 6px;
                margin: 2px;
            }}
            QScrollBar::handle:vertical {{
                background: {BORDER_LIGHT};
                border-radius: 5px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {PRIMARY};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setSpacing(25)
        content_layout.setContentsMargins(30, 30, 30, 30)
        
        # ======================
        # QUICK PASTE SECTION
        # ======================
        quick_group = self._create_group_box("⚡ Quick Add (Auto-Parse)", "primary")
        quick_layout = QVBoxLayout()
        quick_layout.setSpacing(15)
        quick_layout.setContentsMargins(25, 25, 25, 25)
        
        quick_desc = QLabel("📋 Paste your complete proxy string here and fields will auto-fill:")
        quick_desc.setStyleSheet(f"""
            color: {TEXT_SECONDARY}; 
            font-size: 12px;
            margin-bottom: 8px;
            font-weight: 500;
        """)
        quick_layout.addWidget(quick_desc)
        
        self.quick_input = QLineEdit()
        self.quick_input.setPlaceholderText("e.g., http://user:pass@192.168.1.1:8080  or  192.168.1.1:8080:user:pass  or  socks5://host:port")
        self.quick_input.setMinimumHeight(45)
        self.quick_input.setStyleSheet(f"""
            QLineEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 12px 18px;
                font-size: 13px;
                font-family: 'Courier New', Monaco, Consolas, monospace;
            }}
            QLineEdit:focus {{
                border: 2px solid {PRIMARY};
                background: rgba(99, 102, 241, 0.05);
            }}
            QLineEdit:hover {{
                border: 2px solid rgba(99, 102, 241, 0.5);
            }}
        """)
        self.quick_input.textChanged.connect(self._auto_parse_proxy)
        quick_layout.addWidget(self.quick_input)
        
        quick_hint = QLabel(
            "💡 <b>Supported formats:</b> IP:PORT  •  IP:PORT:USER:PASS  •  "
            "TYPE://USER:PASS@HOST:PORT  •  TYPE://HOST:PORT"
        )
        quick_hint.setWordWrap(True)
        quick_hint.setStyleSheet(f"""
            color: {TEXT_SECONDARY}; 
            font-size: 11px; 
            margin-top: 10px;
            padding: 12px 15px;
            background: rgba(99, 102, 241, 0.08);
            border-radius: 8px;
            border-left: 3px solid {PRIMARY};
        """)
        quick_layout.addWidget(quick_hint)
        
        quick_group.setLayout(quick_layout)
        content_layout.addWidget(quick_group)
        
        # ======================
        # SEPARATOR
        # ======================
        separator = QWidget()
        separator.setFixedHeight(2)
        separator.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 transparent, stop:0.5 {BORDER}, stop:1 transparent);
            margin: 5px 50px;
        """)
        content_layout.addWidget(separator)
        
        # ======================
        # CONNECTION DETAILS (2-column grid)
        # ======================
        connection_group = self._create_group_box("🔌 Connection Details", "normal")
        connection_layout = QGridLayout()
        connection_layout.setSpacing(20)
        connection_layout.setContentsMargins(25, 25, 25, 25)
        connection_layout.setColumnStretch(0, 1)
        connection_layout.setColumnStretch(1, 1)
        
        # Row 0: Display Name (full width)
        name_label = self._create_label("Display Name *", required=True)
        connection_layout.addWidget(name_label, 0, 0, 1, 2)
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g., US Proxy - New York - Fast")
        self.name_edit.setMinimumHeight(42)
        self._style_input(self.name_edit)
        connection_layout.addWidget(self.name_edit, 1, 0, 1, 2)
        
        # Row 2: Type and Status
        type_label = self._create_label("Proxy Type *", required=True)
        connection_layout.addWidget(type_label, 2, 0)
        
        status_label = self._create_label("Status")
        connection_layout.addWidget(status_label, 2, 1)
        
        # Row 3: Type combo and Active checkbox
        self.type_combo = QComboBox()
        self.type_combo.addItems(["HTTP", "HTTPS", "SOCKS4", "SOCKS5"])
        self.type_combo.setMinimumHeight(42)
        self._style_combo(self.type_combo)
        connection_layout.addWidget(self.type_combo, 3, 0)
        
        self.active_check = QCheckBox("✅ Active (enabled)")
        self.active_check.setChecked(True)
        self._style_checkbox(self.active_check)
        connection_layout.addWidget(self.active_check, 3, 1, Qt.AlignmentFlag.AlignVCenter)
        
        # Row 4: Host
        host_label = self._create_label("Host Address *", required=True)
        connection_layout.addWidget(host_label, 4, 0)
        
        # Row 4: Port
        port_label = self._create_label("Port *", required=True)
        connection_layout.addWidget(port_label, 4, 1)
        
        # Row 5: Host and Port inputs
        self.host_edit = QLineEdit()
        self.host_edit.setPlaceholderText("192.168.1.1 or proxy.example.com")
        self.host_edit.setMinimumHeight(42)
        self._style_input(self.host_edit)
        connection_layout.addWidget(self.host_edit, 5, 0)
        
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(8080)
        self.port_spin.setMinimumHeight(42)
        self._style_spinbox(self.port_spin)
        connection_layout.addWidget(self.port_spin, 5, 1)
        
        connection_group.setLayout(connection_layout)
        content_layout.addWidget(connection_group)
        
        # ======================
        # AUTHENTICATION (2-column grid)
        # ======================
        auth_group = self._create_group_box("🔐 Authentication (Optional)", "normal")
        auth_layout = QGridLayout()
        auth_layout.setSpacing(20)
        auth_layout.setContentsMargins(25, 25, 25, 25)
        auth_layout.setColumnStretch(0, 1)
        auth_layout.setColumnStretch(1, 1)
        
        # Row 0: Labels
        username_label = self._create_label("Username")
        auth_layout.addWidget(username_label, 0, 0)
        
        password_label = self._create_label("Password")
        auth_layout.addWidget(password_label, 0, 1)
        
        # Row 1: Inputs
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("Username (if required)")
        self.username_edit.setMinimumHeight(42)
        self._style_input(self.username_edit)
        auth_layout.addWidget(self.username_edit, 1, 0)
        
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Password (if required)")
        self.password_edit.setMinimumHeight(42)
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self._style_input(self.password_edit)
        auth_layout.addWidget(self.password_edit, 1, 1)
        
        auth_group.setLayout(auth_layout)
        content_layout.addWidget(auth_group)
        
        # ======================
        # LOCATION & NOTES (2-column grid)
        # ======================
        extra_group = self._create_group_box("🌍 Additional Information (Optional)", "normal")
        extra_layout = QGridLayout()
        extra_layout.setSpacing(20)
        extra_layout.setContentsMargins(25, 25, 25, 25)
        extra_layout.setColumnStretch(0, 1)
        extra_layout.setColumnStretch(1, 1)
        
        # Row 0: Location labels
        country_label = self._create_label("Country")
        extra_layout.addWidget(country_label, 0, 0)
        
        city_label = self._create_label("City")
        extra_layout.addWidget(city_label, 0, 1)
        
        # Row 1: Location inputs
        self.country_edit = QLineEdit()
        self.country_edit.setPlaceholderText("e.g., United States")
        self.country_edit.setMinimumHeight(42)
        self._style_input(self.country_edit)
        extra_layout.addWidget(self.country_edit, 1, 0)
        
        self.city_edit = QLineEdit()
        self.city_edit.setPlaceholderText("e.g., New York")
        self.city_edit.setMinimumHeight(42)
        self._style_input(self.city_edit)
        extra_layout.addWidget(self.city_edit, 1, 1)
        
        # Row 2: Notes label (spans 2 columns)
        notes_label = self._create_label("Notes")
        notes_label.setStyleSheet(notes_label.styleSheet() + "margin-top: 10px;")
        extra_layout.addWidget(notes_label, 2, 0, 1, 2)
        
        # Row 3: Notes input (spans 2 columns)
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Additional notes about this proxy (provider, purchase date, performance notes, etc.)")
        self.notes_edit.setMaximumHeight(100)
        self.notes_edit.setMinimumHeight(100)
        self.notes_edit.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 12px 15px;
                font-size: 13px;
                line-height: 1.5;
            }}
            QTextEdit:focus {{
                border: 2px solid {PRIMARY};
            }}
        """)
        extra_layout.addWidget(self.notes_edit, 3, 0, 1, 2)
        
        extra_group.setLayout(extra_layout)
        content_layout.addWidget(extra_group)
        
        # Add some bottom spacing
        content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll, 1)  # stretch factor 1
        
        # ======================
        # FOOTER WITH BUTTONS
        # ======================
        footer = QWidget()
        footer.setStyleSheet(f"""
            background: {BG_DARK};
            padding: 20px 30px;
            border-top: 1px solid {BORDER};
        """)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(0, 0, 0, 0)
        footer_layout.setSpacing(15)
        
        # Test button (left side)
        self.test_btn = QPushButton("🔍 Test Connection")
        self.test_btn.setMinimumHeight(45)
        self.test_btn.setMinimumWidth(150)
        self._style_button_primary(self.test_btn)
        self.test_btn.clicked.connect(self._test_connection)
        footer_layout.addWidget(self.test_btn)
        
        footer_layout.addStretch()
        
        # Cancel and Save buttons (right side)
        self.cancel_btn = QPushButton("✖️ Cancel")
        self.cancel_btn.setMinimumHeight(45)
        self.cancel_btn.setMinimumWidth(130)
        self._style_button_secondary(self.cancel_btn)
        self.cancel_btn.clicked.connect(self.reject)
        footer_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("💾 Save Proxy")
        self.save_btn.setMinimumHeight(45)
        self.save_btn.setMinimumWidth(150)
        self._style_button_primary(self.save_btn)
        self.save_btn.clicked.connect(self._save_proxy)
        footer_layout.addWidget(self.save_btn)
        
        main_layout.addWidget(footer)
    
    # ======================
    # STYLING HELPERS
    # ======================
    
    def _create_group_box(self, title: str, style: str = "normal") -> QGroupBox:
        """Create a styled group box."""
        group = QGroupBox(title)
        if style == "primary":
            group.setStyleSheet(f"""
                QGroupBox {{
                    font-size: 15px;
                    font-weight: 600;
                    color: {TEXT_PRIMARY};
                    border: 2px solid {PRIMARY};
                    border-radius: 12px;
                    margin-top: 20px;
                    padding-top: 25px;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 {BG_DARK}, stop:1 rgba(99, 102, 241, 0.05));
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    left: 25px;
                    top: 10px;
                    padding: 0 12px;
                    background: {BG_MEDIUM};
                }}
            """)
        else:
            group.setStyleSheet(f"""
                QGroupBox {{
                    font-size: 15px;
                    font-weight: 600;
                    color: {TEXT_PRIMARY};
                    border: 1px solid {BORDER};
                    border-radius: 12px;
                    margin-top: 20px;
                    padding-top: 25px;
                    background: {BG_DARK};
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    left: 25px;
                    top: 10px;
                    padding: 0 12px;
                    background: {BG_MEDIUM};
                }}
            """)
        return group
    
    def _create_label(self, text: str, required: bool = False) -> QLabel:
        """Create a styled form label."""
        label = QLabel(text)
        color = TEXT_PRIMARY if required else TEXT_SECONDARY
        label.setStyleSheet(f"""
            color: {color};
            font-weight: {'600' if required else '500'};
            font-size: 12px;
            margin-bottom: 5px;
        """)
        return label
    
    def _style_input(self, widget: QLineEdit):
        """Style a text input field."""
        widget.setStyleSheet(f"""
            QLineEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 10px 15px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid {PRIMARY};
            }}
            QLineEdit:hover {{
                border: 1px solid rgba(99, 102, 241, 0.5);
            }}
        """)
    
    def _style_combo(self, widget: QComboBox):
        """Style a combo box."""
        widget.setStyleSheet(f"""
            QComboBox {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 10px 15px;
                font-size: 13px;
            }}
            QComboBox:focus {{
                border: 2px solid {PRIMARY};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 35px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 7px solid {TEXT_PRIMARY};
                margin-right: 12px;
            }}
            QComboBox QAbstractItemView {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                selection-background-color: {PRIMARY};
                border: 1px solid {BORDER};
                outline: none;
                padding: 5px;
            }}
        """)
    
    def _style_spinbox(self, widget: QSpinBox):
        """Style a spin box."""
        widget.setStyleSheet(f"""
            QSpinBox {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 10px 15px;
                font-size: 13px;
            }}
            QSpinBox:focus {{
                border: 2px solid {PRIMARY};
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background: rgba(99, 102, 241, 0.1);
                border: none;
                width: 28px;
                border-radius: 5px;
                margin: 2px;
            }}
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
                background: {PRIMARY};
            }}
        """)
    
    def _style_checkbox(self, widget: QCheckBox):
        """Style a checkbox."""
        widget.setStyleSheet(f"""
            QCheckBox {{
                color: {TEXT_PRIMARY};
                font-size: 14px;
                spacing: 12px;
                padding: 10px;
            }}
            QCheckBox::indicator {{
                width: 26px;
                height: 26px;
                border: 2px solid {BORDER};
                border-radius: 8px;
                background: {BG_DARK};
            }}
            QCheckBox::indicator:hover {{
                border-color: {PRIMARY};
                background: rgba(99, 102, 241, 0.1);
            }}
            QCheckBox::indicator:checked {{
                background: {PRIMARY};
                border-color: {PRIMARY};
            }}
        """)
    
    def _style_button_primary(self, button: QPushButton):
        """Style a primary button."""
        button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {PRIMARY}, stop:1 #8B5CF6);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 30px;
                font-size: 14px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 #8B5CF6, stop:1 {PRIMARY});
            }}
            QPushButton:pressed {{
                background: {PRIMARY};
            }}
            QPushButton:disabled {{
                background: {BG_MEDIUM};
                color: {TEXT_SECONDARY};
            }}
        """)
    
    def _style_button_secondary(self, button: QPushButton):
        """Style a secondary button."""
        button.setStyleSheet(f"""
            QPushButton {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 12px 30px;
                font-size: 14px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {BORDER};
                border-color: {PRIMARY};
            }}
            QPushButton:pressed {{
                background: {BG_DARK};
            }}
        """)
    
    # ======================
    # LOGIC FUNCTIONS
    # ======================
    
    def _auto_parse_proxy(self, text: str):
        """Automatically parse proxy string and fill in fields."""
        if not text.strip():
            return
        
        try:
            proxy_info = self.proxy_manager.parse_proxy_string(text)
            
            if proxy_info:
                # Block signals to prevent recursive calls
                self.host_edit.blockSignals(True)
                self.port_spin.blockSignals(True)
                self.username_edit.blockSignals(True)
                self.password_edit.blockSignals(True)
                self.type_combo.blockSignals(True)
                
                # Fill in parsed information
                self.host_edit.setText(proxy_info.host)
                self.port_spin.setValue(proxy_info.port)
                
                # Set proxy type
                try:
                    type_index = self.type_combo.findText(proxy_info.type.value)
                    if type_index >= 0:
                        self.type_combo.setCurrentIndex(type_index)
                except:
                    pass
                
                # Fill in authentication
                if proxy_info.username:
                    self.username_edit.setText(proxy_info.username)
                if proxy_info.password:
                    self.password_edit.setText(proxy_info.password)
                
                # Auto-generate name if empty
                if not self.name_edit.text():
                    name = f"{proxy_info.type.value} - {proxy_info.host}:{proxy_info.port}"
                    self.name_edit.setText(name)
                
                # Unblock signals
                self.host_edit.blockSignals(False)
                self.port_spin.blockSignals(False)
                self.username_edit.blockSignals(False)
                self.password_edit.blockSignals(False)
                self.type_combo.blockSignals(False)
                
        except Exception as e:
            # Silently fail - user might still be typing
            pass
    
    def _load_proxy_data(self):
        """Load existing proxy data for editing."""
        if not self.proxy_id:
            return
            
        proxy = self.db.get_proxy(self.proxy_id)
        if not proxy:
            return
            
        self.name_edit.setText(proxy.get("name", ""))
        self.host_edit.setText(proxy.get("host", ""))
        self.port_spin.setValue(proxy.get("port", 8080))
        
        proxy_type = proxy.get("proxy_type", "HTTP")
        index = self.type_combo.findText(proxy_type)
        if index >= 0:
            self.type_combo.setCurrentIndex(index)
            
        self.username_edit.setText(proxy.get("username", ""))
        self.password_edit.setText(proxy.get("password", ""))
        self.country_edit.setText(proxy.get("country", ""))
        self.city_edit.setText(proxy.get("city", ""))
        self.notes_edit.setPlainText(proxy.get("notes", ""))
        self.active_check.setChecked(bool(proxy.get("is_active", 1)))
    
    def _test_connection(self):
        """Test the proxy connection."""
        if not self.host_edit.text().strip():
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Please enter a host address!")
            msg.setWindowTitle("Validation Error")
            style_message_box(msg, "warning")
            msg.exec()
            return
            
        proxy_info = ProxyInfo(
            host=self.host_edit.text().strip(),
            port=self.port_spin.value(),
            type=ProxyType[self.type_combo.currentText()],
            username=self.username_edit.text().strip() or None,
            password=self.password_edit.text().strip() or None
        )
        
        if not self.proxy_manager.validate_proxy_format(proxy_info):
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Invalid proxy format!")
            msg.setWindowTitle("Validation Error")
            style_message_box(msg, "warning")
            msg.exec()
            return
            
        self.test_btn.setEnabled(False)
        self.test_btn.setText("Testing...")
        
        result = self.proxy_manager.test_proxy(proxy_info, timeout=10)
        
        self.test_btn.setEnabled(True)
        self.test_btn.setText("🔍 Test Connection")
        
        msg = QMessageBox(self)
        if result["success"]:
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText(f"✅ Proxy is working!\n\nResponse Time: {result['response_time']:.2f}s")
            msg.setWindowTitle("Test Success")
            style_message_box(msg, "success")
        else:
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(f"❌ Proxy test failed!\n\nError: {result['error']}")
            msg.setWindowTitle("Test Failed")
            style_message_box(msg, "warning")
            
        msg.exec()
    
    def _save_proxy(self):
        """Save the proxy configuration."""
        # Validate required fields
        if not self.name_edit.text().strip():
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Please enter a name for this proxy!")
            msg.setWindowTitle("Validation Error")
            style_message_box(msg, "warning")
            msg.exec()
            return
            
        if not self.host_edit.text().strip():
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Please enter a host address!")
            msg.setWindowTitle("Validation Error")
            style_message_box(msg, "warning")
            msg.exec()
            return
            
        # Prepare data
        proxy_data = {
            "name": self.name_edit.text().strip(),
            "host": self.host_edit.text().strip(),
            "port": self.port_spin.value(),
            "proxy_type": self.type_combo.currentText(),
            "username": self.username_edit.text().strip(),
            "password": self.password_edit.text().strip(),
            "country": self.country_edit.text().strip(),
            "city": self.city_edit.text().strip(),
            "notes": self.notes_edit.toPlainText().strip(),
            "is_active": 1 if self.active_check.isChecked() else 0,
            "last_checked": None,
            "response_time": None
        }
        
        try:
            if self.proxy_id:
                self.db.update_proxy(self.proxy_id, proxy_data)
            else:
                self.db.add_proxy(proxy_data)
                
            self.accept()
            
        except Exception as e:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText(f"Error saving proxy: {str(e)}")
            msg.setWindowTitle("Save Error")
            style_message_box(msg, "error")
            msg.exec()
