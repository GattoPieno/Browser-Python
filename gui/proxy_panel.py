"""
Proxy Management Panel

This module provides the UI for managing proxy servers used by browser profiles.
Features include:
- Add, edit, delete proxy configurations
- Test proxy connectivity
- Import/export proxy lists
- Real-time status indicators
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QHeaderView, QMenu, QMessageBox, QFileDialog,
    QLineEdit, QComboBox
)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QColor, QBrush, QShowEvent
from typing import List, Dict, Any, Optional

from gui.styles import (
    PRIMARY, BG_DARK, BG_MEDIUM, TEXT_PRIMARY, TEXT_SECONDARY, 
    BORDER, ACCENT, style_message_box
)
from gui.proxy_dialog import ProxyDialog
from database.db import Database
from utils.proxy_manager import ProxyManager


class ProxyPanel(QWidget):
    """Panel for managing proxy configurations."""
    
    def __init__(self, db: Database, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.db = db
        self.proxy_manager = ProxyManager()
        self._animation_played = False  # Track animation state
        self._data_loaded = False  # Track data loading state
        self._init_ui()
        # Load data immediately
        self._load_proxies()
    
    def showEvent(self, a0: Optional[QShowEvent]) -> None:
        """Override showEvent - no animation for proxy panel."""
        super().showEvent(a0)
        # No animation, just show normally
        
    def _init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title and Search Bar
        header_layout = QHBoxLayout()
        
        title = QLabel("🌐 Proxy Management")
        title.setStyleSheet(f"""
            font-size: 24px;
            font-weight: bold;
            color: {TEXT_PRIMARY};
            padding: 0px;
        """)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Search box
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍 Search proxies...")
        self.search_box.setFixedWidth(250)
        self.search_box.setStyleSheet(f"""
            QLineEdit {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 1px solid {PRIMARY};
            }}
        """)
        self.search_box.textChanged.connect(self._filter_proxies)  # type: ignore
        header_layout.addWidget(self.search_box)
        
        # Filter by type
        self.type_filter = QComboBox()
        self.type_filter.addItems(["All Types", "HTTP", "HTTPS", "SOCKS4", "SOCKS5"])  # type: ignore
        self.type_filter.setFixedWidth(150)
        self.type_filter.setStyleSheet(f"""
            QComboBox {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {TEXT_PRIMARY};
                margin-right: 8px;
            }}
            QComboBox QAbstractItemView {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                selection-background-color: {PRIMARY};
                border: 1px solid {BORDER};
            }}
        """)
        self.type_filter.currentTextChanged.connect(self._filter_proxies)  # type: ignore
        header_layout.addWidget(self.type_filter)
        
        layout.addLayout(header_layout)
        
        # Toolbar
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setSpacing(10)
        
        btn_style = f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {PRIMARY}, stop:1 {ACCENT});
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {ACCENT}, stop:1 {PRIMARY});
            }}
            QPushButton:disabled {{
                background: {BG_MEDIUM};
                color: {TEXT_SECONDARY};
            }}
        """
        
        self.btn_add = QPushButton("➕ Add Proxy")
        self.btn_add.setStyleSheet(btn_style)
        self.btn_add.clicked.connect(self._add_proxy)  # type: ignore
        toolbar_layout.addWidget(self.btn_add)
        
        self.btn_edit = QPushButton("✏️ Edit")
        self.btn_edit.setStyleSheet(btn_style)
        self.btn_edit.clicked.connect(self._edit_proxy)  # type: ignore
        self.btn_edit.setEnabled(False)
        toolbar_layout.addWidget(self.btn_edit)
        
        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setStyleSheet(btn_style)
        self.btn_delete.clicked.connect(self._delete_proxy)  # type: ignore
        self.btn_delete.setEnabled(False)
        toolbar_layout.addWidget(self.btn_delete)
        
        self.btn_test = QPushButton("🔍 Test")
        self.btn_test.setStyleSheet(btn_style)
        self.btn_test.clicked.connect(self._test_proxy)  # type: ignore
        self.btn_test.setEnabled(False)
        toolbar_layout.addWidget(self.btn_test)
        
        toolbar_layout.addStretch()
        
        self.btn_import = QPushButton("📥 Import")
        self.btn_import.setStyleSheet(btn_style)
        self.btn_import.clicked.connect(self._import_proxies)  # type: ignore
        toolbar_layout.addWidget(self.btn_import)
        
        self.btn_export = QPushButton("📤 Export")
        self.btn_export.setStyleSheet(btn_style)
        self.btn_export.clicked.connect(self._export_proxies)  # type: ignore
        toolbar_layout.addWidget(self.btn_export)
        
        layout.addLayout(toolbar_layout)
        
        # Proxy Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([  # type: ignore
            "Name", "Host", "Port", "Type", "Country", "Status", "Last Checked"
        ])
        
        # Table styling
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                gridline-color: {BORDER};
            }}
            QTableWidget::item {{
                padding: 8px;
                border-bottom: 1px solid {BORDER};
            }}
            QTableWidget::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
            QTableWidget::item:hover {{
                background: rgba(99, 102, 241, 0.1);
            }}
            QHeaderView::section {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                font-weight: bold;
                padding: 10px;
                border: none;
                border-bottom: 2px solid {PRIMARY};
                border-right: 1px solid {BORDER};
            }}
            QTableWidget QTableCornerButton::section {{
                background: {BG_DARK};
                border: none;
            }}
        """)
        
        # Table properties
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)  # type: ignore
        self.table.verticalHeader().setVisible(False)  # type: ignore
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_context_menu)  # type: ignore
        self.table.itemSelectionChanged.connect(self._on_selection_changed)  # type: ignore
        self.table.itemDoubleClicked.connect(self._edit_proxy)  # type: ignore
        
        layout.addWidget(self.table)
        
        # Statistics Bar
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        
        self.lbl_total = self._create_stat_label("Total", "0", "📊")
        self.lbl_active = self._create_stat_label("Active", "0", "✅")
        self.lbl_inactive = self._create_stat_label("Inactive", "0", "⏸️")
        self.lbl_working = self._create_stat_label("Working", "0", "🟢")
        
        stats_layout.addWidget(self.lbl_total)
        stats_layout.addWidget(self.lbl_active)
        stats_layout.addWidget(self.lbl_inactive)
        stats_layout.addWidget(self.lbl_working)
        stats_layout.addStretch()
        
        layout.addLayout(stats_layout)
        
    def _create_stat_label(self, title: str, value: str, icon: str) -> QLabel:
        """Create a styled statistics label."""
        label = QLabel(f"{icon} {title}: {value}")
        label.setStyleSheet(f"""
            QLabel {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
            }}
        """)
        return label
        
    def _load_proxies(self):
        """Load all proxies from database."""
        try:
            proxies = self.db.get_proxies()
            self._populate_table(proxies)
            self._update_statistics(proxies)
        except Exception as e:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(f"Error loading proxies: {str(e)}")
            msg.setWindowTitle("Load Error")
            style_message_box(msg, "warning")
            msg.exec()
            
    def _populate_table(self, proxies: List[Dict[str, Any]]):
        """Populate table with proxy data."""
        self.table.setRowCount(len(proxies))
        
        for row, proxy in enumerate(proxies):
            # Name
            name_item = QTableWidgetItem(proxy.get("name", ""))
            self.table.setItem(row, 0, name_item)
            
            # Host
            host_item = QTableWidgetItem(proxy.get("host", ""))
            self.table.setItem(row, 1, host_item)
            
            # Port
            port_item = QTableWidgetItem(str(proxy.get("port", "")))
            self.table.setItem(row, 2, port_item)
            
            # Type
            type_item = QTableWidgetItem(proxy.get("proxy_type", ""))
            self.table.setItem(row, 3, type_item)
            
            # Country
            country_item = QTableWidgetItem(proxy.get("country", "N/A"))
            self.table.setItem(row, 4, country_item)
            
            # Status
            is_active = proxy.get("is_active", 0)
            status_item = QTableWidgetItem("✅ Active" if is_active else "⏸️ Inactive")
            if is_active:
                status_item.setForeground(QBrush(QColor("#10B981")))
            else:
                status_item.setForeground(QBrush(QColor(TEXT_SECONDARY)))
            self.table.setItem(row, 5, status_item)
            
            # Last Checked
            last_checked = proxy.get("last_checked", "Never")
            checked_item = QTableWidgetItem(last_checked if last_checked else "Never")
            self.table.setItem(row, 6, checked_item)
            
            # Store proxy id in first column
            name_item.setData(Qt.ItemDataRole.UserRole, proxy.get("id"))
            
    def _update_statistics(self, proxies: List[Dict[str, Any]]):
        """Update statistics labels."""
        total = len(proxies)
        active = sum(1 for p in proxies if p.get("is_active", 0))
        inactive = total - active
        working = sum(1 for p in proxies if p.get("last_checked") and p.get("response_time"))
        
        self.lbl_total.setText(f"📊 Total: {total}")
        self.lbl_active.setText(f"✅ Active: {active}")
        self.lbl_inactive.setText(f"⏸️ Inactive: {inactive}")
        self.lbl_working.setText(f"🟢 Working: {working}")
        
    def _filter_proxies(self):
        """Filter proxies based on search text and type."""
        search_text = self.search_box.text().lower()
        type_filter = self.type_filter.currentText()
        
        for row in range(self.table.rowCount()):
            show = True
            
            # Check search text
            if search_text:
                match = False
                for col in range(self.table.columnCount()):
                    item = self.table.item(row, col)
                    if item and search_text in item.text().lower():
                        match = True
                        break
                show = show and match
                
            # Check type filter
            if type_filter != "All Types":
                type_item = self.table.item(row, 3)
                if type_item:
                    show = show and (type_item.text() == type_filter)
                    
            self.table.setRowHidden(row, not show)
            
    def _on_selection_changed(self):
        """Handle selection changes."""
        selected = len(self.table.selectedItems()) > 0
        self.btn_edit.setEnabled(selected)
        self.btn_delete.setEnabled(selected)
        self.btn_test.setEnabled(selected)
        
    def _add_proxy(self):
        """Open dialog to add new proxy."""
        dialog = ProxyDialog(self.db, parent=self)
        if dialog.exec():
            self._load_proxies()
            
    def _edit_proxy(self):
        """Open dialog to edit selected proxy."""
        selected_rows = set(item.row() for item in self.table.selectedItems())
        if not selected_rows:
            return
            
        row = list(selected_rows)[0]
        name_item = self.table.item(row, 0)
        if name_item:
            proxy_id = name_item.data(Qt.ItemDataRole.UserRole)
            
            dialog = ProxyDialog(self.db, proxy_id=proxy_id, parent=self)
            if dialog.exec():
                self._load_proxies()
            
    def _delete_proxy(self):
        """Delete selected proxies."""
        selected_rows = set(item.row() for item in self.table.selectedItems())
        if not selected_rows:
            return
            
        # Confirmation dialog
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setText(f"Delete {len(selected_rows)} selected proxy(s)?")
        msg.setWindowTitle("Confirm Delete")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        style_message_box(msg, "question")
        
        if msg.exec() == QMessageBox.StandardButton.Yes:
            for row in selected_rows:
                name_item = self.table.item(row, 0)
                if name_item:
                    proxy_id = name_item.data(Qt.ItemDataRole.UserRole)
                    try:
                        self.db.delete_proxy(proxy_id)
                    except Exception as e:
                        error_msg = QMessageBox(self)
                        error_msg.setIcon(QMessageBox.Icon.Warning)
                        error_msg.setText(f"Error deleting proxy: {str(e)}")
                        error_msg.setWindowTitle("Delete Error")
                        style_message_box(error_msg, "warning")
                        error_msg.exec()
                    
            self._load_proxies()
            
    def _test_proxy(self):
        """Test selected proxy connectivity."""
        selected_rows = set(item.row() for item in self.table.selectedItems())
        if not selected_rows:
            return
            
        row = list(selected_rows)[0]
        name_item = self.table.item(row, 0)
        if not name_item:
            return
        proxy_id = name_item.data(Qt.ItemDataRole.UserRole)
        
        proxy_data = self.db.get_proxy(proxy_id)
        if not proxy_data:
            return
        
        # Show testing message
        testing_msg = QMessageBox(self)
        testing_msg.setIcon(QMessageBox.Icon.Information)
        testing_msg.setText(f"Testing proxy {proxy_data['host']}:{proxy_data['port']}...\n\nThis may take up to 10 seconds.")
        testing_msg.setWindowTitle("Testing Proxy")
        testing_msg.setStandardButtons(QMessageBox.StandardButton.NoButton)
        style_message_box(testing_msg, "info")
        testing_msg.setWindowModality(Qt.WindowModality.NonModal)
        testing_msg.show()
        
        # Process events to show the dialog
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()
        
        try:
            # Test proxy
            from utils.proxy_manager import ProxyInfo, ProxyType
            proxy_info = ProxyInfo(
                host=proxy_data["host"],
                port=proxy_data["port"],
                type=ProxyType[proxy_data["proxy_type"]],
                username=proxy_data.get("username"),
                password=proxy_data.get("password")
            )
            
            result = self.proxy_manager.test_proxy(proxy_info)
            
            # Close testing message
            testing_msg.close()
            
            msg = QMessageBox(self)
            if result["success"]:
                msg.setIcon(QMessageBox.Icon.Information)
                
                # Build success message
                message_parts = [
                    "✅ Proxy is working!",
                    "",
                    f"Response Time: {result['response_time']:.2f}s",
                ]
                
                if result.get("ip"):
                    message_parts.append(f"Detected IP: {result['ip']}")
                
                msg.setText("\n".join(message_parts))
                msg.setWindowTitle("Test Success")
                style_message_box(msg, "success")
                
                # Update database
                from datetime import datetime
                proxy_data["last_checked"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                proxy_data["response_time"] = result["response_time"]
                self.db.update_proxy(proxy_id, proxy_data)
            else:
                msg.setIcon(QMessageBox.Icon.Warning)
                
                error_message = result.get('error', 'Unknown error')
                msg.setText(f"❌ Proxy test failed!\n\nError: {error_message}")
                msg.setWindowTitle("Test Failed")
                style_message_box(msg, "warning")
                
            msg.exec()
            self._load_proxies()
            
        except Exception as e:
            testing_msg.close()
            
            error_msg = QMessageBox(self)
            error_msg.setIcon(QMessageBox.Icon.Critical)
            error_msg.setText(f"Error during proxy test:\n\n{str(e)}")
            error_msg.setWindowTitle("Test Error")
            style_message_box(error_msg, "error")
            error_msg.exec()
        
    def _import_proxies(self):
        """Import proxies from file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Proxies",
            "",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if not file_path:
            return
            
        try:
            with open(file_path, 'r') as f:
                lines = f.readlines()
                
            imported = 0
            for line in lines:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                    
                try:
                    proxy_info = self.proxy_manager.parse_proxy_string(line)
                    if proxy_info and self.proxy_manager.validate_proxy_format(proxy_info):
                        proxy_data: Dict[str, Any] = {
                            "name": f"{proxy_info.host}:{proxy_info.port}",
                            "host": proxy_info.host,
                            "port": proxy_info.port,
                            "proxy_type": proxy_info.type.name,
                            "username": proxy_info.username or "",
                            "password": proxy_info.password or "",
                            "country": "",
                            "city": "",
                            "is_active": 1,
                            "last_checked": None,
                            "response_time": None,
                            "notes": ""
                        }
                        self.db.add_proxy(proxy_data)
                        imported += 1
                except Exception as e:
                    print(f"Error parsing line: {line} - {e}")
                    
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText(f"Successfully imported {imported} proxies!")
            msg.setWindowTitle("Import Complete")
            style_message_box(msg, "success")
            msg.exec()
            
            self._load_proxies()
            
        except Exception as e:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(f"Error importing proxies: {str(e)}")
            msg.setWindowTitle("Import Error")
            style_message_box(msg, "warning")
            msg.exec()
            
    def _export_proxies(self):
        """Export proxies to file."""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Proxies",
            "proxies.txt",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if not file_path:
            return
            
        try:
            proxies = self.db.get_proxies()
            with open(file_path, 'w') as f:
                for proxy in proxies:
                    proxy_type = proxy.get("proxy_type", "http").lower()
                    host = proxy.get("host", "")
                    port = proxy.get("port", "")
                    username = proxy.get("username", "")
                    password = proxy.get("password", "")
                    
                    if username and password:
                        line = f"{proxy_type}://{username}:{password}@{host}:{port}\n"
                    else:
                        line = f"{proxy_type}://{host}:{port}\n"
                        
                    f.write(line)
                    
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText(f"Successfully exported {len(proxies)} proxies!")
            msg.setWindowTitle("Export Complete")
            style_message_box(msg, "success")
            msg.exec()
            
        except Exception as e:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText(f"Error exporting proxies: {str(e)}")
            msg.setWindowTitle("Export Error")
            style_message_box(msg, "warning")
            msg.exec()
            
    def _show_context_menu(self, position: QPoint) -> None:
        """Show context menu for proxy table."""
        if not self.table.selectedItems():
            return
            
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 5px;
            }}
            QMenu::item {{
                padding: 8px 20px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
        """)
        
        edit_action = menu.addAction("✏️ Edit")  # type: ignore
        test_action = menu.addAction("🔍 Test")  # type: ignore
        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Delete")  # type: ignore
        
        viewport = self.table.viewport()
        if viewport:
            action = menu.exec(viewport.mapToGlobal(position))  # type: ignore
            
            if action == edit_action:
                self._edit_proxy()
            elif action == test_action:
                self._test_proxy()
            elif action == delete_action:
                self._delete_proxy()
