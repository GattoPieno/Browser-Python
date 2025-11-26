"""
Live Activity Dashboard - Real-time Activity Monitor với khả năng chỉnh sửa
Hiển thị TẤT CẢ hoạt động real-time và cho phép chỉnh sửa trực tiếp
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QTextEdit, QGroupBox,
    QMessageBox, QSplitter, QLineEdit, QComboBox, QSpinBox,
    QDialog, QFormLayout, QDialogButtonBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QTabWidget, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QBrush
from datetime import datetime
from pathlib import Path
import json
from typing import Dict, Any, List

from gui.styles import (
    PRIMARY, SECONDARY, SUCCESS, DANGER, WARNING,
    BG_DARK, BG_MEDIUM, BG_LIGHT, CARD_BG,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER
)


class ActivityEditDialog(QDialog):
    """Dialog để chỉnh sửa một action"""
    
    def __init__(self, action_data: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.action_data = action_data.copy()
        self.setWindowTitle("✏️ Edit Action")
        self.setMinimumWidth(500)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Form
        form_layout = QFormLayout()
        
        # Type
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "text_input", "key_press", "mouse_click", 
            "mouse_move", "mouse_scroll", "screenshot",
            "navigate", "wait"
        ])
        self.type_combo.setCurrentText(self.action_data.get("type", ""))
        form_layout.addRow("Action Type:", self.type_combo)
        
        # Common fields based on type
        action_type = self.action_data.get("type", "")
        
        if action_type == "text_input":
            self.text_edit = QTextEdit()
            self.text_edit.setPlainText(self.action_data.get("text", ""))
            self.text_edit.setMaximumHeight(100)
            form_layout.addRow("Text:", self.text_edit)
        
        elif action_type == "key_press":
            self.key_edit = QLineEdit()
            self.key_edit.setText(self.action_data.get("key", ""))
            form_layout.addRow("Key:", self.key_edit)
        
        elif action_type in ["mouse_click", "mouse_move"]:
            self.x_spin = QSpinBox()
            self.x_spin.setMaximum(10000)
            self.x_spin.setValue(self.action_data.get("x", 0))
            form_layout.addRow("X Position:", self.x_spin)
            
            self.y_spin = QSpinBox()
            self.y_spin.setMaximum(10000)
            self.y_spin.setValue(self.action_data.get("y", 0))
            form_layout.addRow("Y Position:", self.y_spin)
            
            if action_type == "mouse_click":
                self.button_combo = QComboBox()
                self.button_combo.addItems(["left", "right", "middle"])
                self.button_combo.setCurrentText(self.action_data.get("button", "left"))
                form_layout.addRow("Button:", self.button_combo)
        
        # Timestamp (read-only)
        timestamp_label = QLabel(self.action_data.get("timestamp", ""))
        timestamp_label.setStyleSheet(f"color: {TEXT_MUTED};")
        form_layout.addRow("Timestamp:", timestamp_label)
        
        # Active window (if available)
        window_info = self.action_data.get("active_window", {})
        if window_info:
            window_label = QLabel(f"{window_info.get('title', 'N/A')}")
            window_label.setStyleSheet(f"color: {TEXT_SECONDARY};")
            form_layout.addRow("Window:", window_label)
        
        layout.addLayout(form_layout)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_updated_action(self) -> Dict[str, Any]:
        """Get updated action data"""
        updated = self.action_data.copy()
        updated["type"] = self.type_combo.currentText()
        
        action_type = updated["type"]
        
        if action_type == "text_input" and hasattr(self, 'text_edit'):
            updated["text"] = self.text_edit.toPlainText()
            updated["length"] = len(updated["text"])
        
        elif action_type == "key_press" and hasattr(self, 'key_edit'):
            updated["key"] = self.key_edit.text()
        
        elif action_type in ["mouse_click", "mouse_move"]:
            if hasattr(self, 'x_spin'):
                updated["x"] = self.x_spin.value()
            if hasattr(self, 'y_spin'):
                updated["y"] = self.y_spin.value()
            if action_type == "mouse_click" and hasattr(self, 'button_combo'):
                updated["button"] = self.button_combo.currentText()
        
        return updated


class LiveActivityDashboard(QWidget):
    """
    Live Activity Dashboard - Hiển thị real-time activities với khả năng chỉnh sửa
    """
    
    action_updated = pyqtSignal(int, dict)  # index, updated_action
    action_deleted = pyqtSignal(int)  # index
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.monitor = None
        self.is_monitoring = False
        self.actions: List[Dict[str, Any]] = []
        
        self._init_monitor()
        self._init_ui()
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_stats)
    
    def _init_monitor(self):
        """Initialize live activity monitor"""
        try:
            from automation.live_activity_monitor import get_live_monitor
            self.monitor = get_live_monitor()
            self.monitor.add_callback(self._on_new_action)
            print("✅ Live Activity Monitor connected")
        except Exception as e:
            print(f"❌ Monitor init error: {e}")
    
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)
        
        # ========== HEADER ==========
        header = self._create_header()
        layout.addWidget(header)
        
        # ========== MAIN CONTENT ==========
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left: Controls + Stats
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right: Activity List + Details
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([350, 650])
        layout.addWidget(splitter, 1)
    
    def _create_header(self) -> QWidget:
        """Create header section"""
        header = QWidget()
        header.setFixedHeight(90)
        header.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {PRIMARY}, stop:1 {SECONDARY});
                border-radius: 12px;
            }}
        """)
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        # Left: Title
        title_layout = QVBoxLayout()
        title = QLabel("🎬 Live Activity Dashboard")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title_layout.addWidget(title)
        
        subtitle = QLabel("Monitor, View & Edit All System Activities in Real-time")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.9);")
        title_layout.addWidget(subtitle)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Right: Live indicator
        self.live_indicator = QLabel("⚫ Idle")
        self.live_indicator.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.live_indicator.setStyleSheet("""
            background: rgba(0, 0, 0, 0.3);
            color: white;
            padding: 10px 20px;
            border-radius: 8px;
        """)
        header_layout.addWidget(self.live_indicator)
        
        return header
    
    def _create_left_panel(self) -> QWidget:
        """Create left control panel"""
        panel = QWidget()
        panel.setMinimumWidth(300)
        panel.setMaximumWidth(450)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        
        # Controls
        controls = self._create_controls_group()
        layout.addWidget(controls)
        
        # Statistics
        stats = self._create_stats_group()
        layout.addWidget(stats)
        
        # Settings
        settings = self._create_settings_group()
        layout.addWidget(settings)
        
        layout.addStretch()
        
        return panel
    
    def _create_controls_group(self) -> QGroupBox:
        """Create controls group"""
        group = QGroupBox("🎮 Recording Controls")
        group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 20px;
                margin-top: 12px;
                font-weight: 500;
                font-size: 11pt;
                color: {TEXT_PRIMARY};
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Start button
        self.start_btn = QPushButton("🔴 START MONITORING")
        self.start_btn.setMinimumHeight(55)
        self.start_btn.clicked.connect(self._on_start_monitoring)
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {SUCCESS}, stop:1 #10B981);
                color: white;
                border: none;
                border-radius: 10px;
                font-weight: 800;
                font-size: 12pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #16A34A, stop:1 #059669);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        layout.addWidget(self.start_btn)
        
        # Stop button
        self.stop_btn = QPushButton("⏹️ STOP MONITORING")
        self.stop_btn.setMinimumHeight(55)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._on_stop_monitoring)
        self.stop_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {DANGER}, stop:1 #F87171);
                color: white;
                border: none;
                border-radius: 10px;
                font-weight: 800;
                font-size: 12pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #DC2626, stop:1 #EF4444);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        layout.addWidget(self.stop_btn)
        
        # Action buttons
        action_layout = QHBoxLayout()
        action_layout.setSpacing(8)
        
        clear_btn = QPushButton("🗑️ Clear")
        clear_btn.setMinimumHeight(42)
        clear_btn.clicked.connect(self._on_clear_actions)
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: {WARNING};
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 700;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: #D97706;
            }}
        """)
        action_layout.addWidget(clear_btn)
        
        save_btn = QPushButton("💾 Save")
        save_btn.setMinimumHeight(42)
        save_btn.clicked.connect(self._on_save_recording)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 700;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: {SECONDARY};
            }}
        """)
        action_layout.addWidget(save_btn)
        
        layout.addLayout(action_layout)
        
        group.setLayout(layout)
        return group
    
    def _create_stats_group(self) -> QGroupBox:
        """Create statistics group"""
        group = QGroupBox("📊 Live Statistics")
        group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 20px;
                margin-top: 12px;
                font-weight: 600;
                font-size: 11pt;
                color: {TEXT_PRIMARY};
            }}
        """)
        
        layout = QVBoxLayout()
        
        stats_container = QWidget()
        stats_container.setStyleSheet(f"""
            background: {BG_DARK};
            border-radius: 8px;
            padding: 15px;
        """)
        stats_layout = QVBoxLayout(stats_container)
        stats_layout.setSpacing(10)
        
        self.session_label = QLabel("Session: Not started")
        self.session_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.session_label.setStyleSheet(f"color: {TEXT_PRIMARY}; background: transparent;")
        stats_layout.addWidget(self.session_label)
        
        self.duration_label = QLabel("Duration: 00:00:00")
        self.duration_label.setStyleSheet(f"color: {TEXT_SECONDARY}; background: transparent;")
        stats_layout.addWidget(self.duration_label)
        
        self.total_actions_label = QLabel("Total Actions: 0")
        self.total_actions_label.setStyleSheet(f"color: {TEXT_SECONDARY}; background: transparent;")
        stats_layout.addWidget(self.total_actions_label)
        
        # Actions breakdown
        self.actions_breakdown_label = QLabel("Breakdown: -")
        self.actions_breakdown_label.setStyleSheet(f"color: {TEXT_MUTED}; background: transparent;")
        self.actions_breakdown_label.setWordWrap(True)
        stats_layout.addWidget(self.actions_breakdown_label)
        
        layout.addWidget(stats_container)
        group.setLayout(layout)
        return group
    
    def _create_settings_group(self) -> QGroupBox:
        """Create settings group"""
        group = QGroupBox("⚙️ Settings")
        group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 20px;
                margin-top: 12px;
                font-weight: 500;
                font-size: 11pt;
                color: {TEXT_PRIMARY};
            }}
        """)
        
        layout = QVBoxLayout()
        
        # Screenshot toggle
        self.screenshot_checkbox = QCheckBox("📸 Enable Screenshots")
        self.screenshot_checkbox.setChecked(True)
        self.screenshot_checkbox.setStyleSheet(f"color: {TEXT_PRIMARY};")
        layout.addWidget(self.screenshot_checkbox)
        
        # Auto-scroll toggle
        self.autoscroll_checkbox = QCheckBox("↓ Auto-scroll to new actions")
        self.autoscroll_checkbox.setChecked(True)
        self.autoscroll_checkbox.setStyleSheet(f"color: {TEXT_PRIMARY};")
        layout.addWidget(self.autoscroll_checkbox)
        
        group.setLayout(layout)
        return group
    
    def _create_right_panel(self) -> QWidget:
        """Create right panel with activity list and details"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 0, 0, 0)
        layout.setSpacing(12)
        
        # Tabs for different views
        tabs = QTabWidget()
        tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 2px solid {BORDER};
                border-radius: 10px;
                background: {CARD_BG};
            }}
            QTabBar::tab {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
            QTabBar::tab:selected {{
                background: {PRIMARY};
                color: white;
            }}
        """)
        
        # Tab 1: List View
        list_tab = self._create_list_view_tab()
        tabs.addTab(list_tab, "📋 List View")
        
        # Tab 2: Table View
        table_tab = self._create_table_view_tab()
        tabs.addTab(table_tab, "📊 Table View")
        
        # Tab 3: JSON View
        json_tab = self._create_json_view_tab()
        tabs.addTab(json_tab, "📄 JSON View")
        
        layout.addWidget(tabs)
        
        return panel
    
    def _create_list_view_tab(self) -> QWidget:
        """Create list view tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Action list
        self.action_list = QListWidget()
        self.action_list.setStyleSheet(f"""
            QListWidget {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 8px;
                font-family: 'Consolas', monospace;
                font-size: 9pt;
            }}
            QListWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {BORDER};
                border-radius: 6px;
                margin: 2px 0;
            }}
            QListWidget::item:hover {{
                background: {BG_MEDIUM};
            }}
            QListWidget::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
        """)
        self.action_list.itemDoubleClicked.connect(self._on_action_double_clicked)
        self.action_list.itemClicked.connect(self._on_action_selected)
        layout.addWidget(self.action_list, 2)
        
        # Details section
        details_group = QGroupBox("📝 Action Details")
        details_group.setStyleSheet(f"""
            QGroupBox {{
                background: {BG_DARK};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 15px;
                margin-top: 10px;
                font-weight: 600;
                color: {TEXT_PRIMARY};
            }}
        """)
        details_layout = QVBoxLayout()
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: none;
                font-family: 'Consolas', monospace;
                font-size: 9pt;
            }}
        """)
        details_layout.addWidget(self.details_text)
        
        # Edit buttons
        edit_btns = QHBoxLayout()
        edit_btns.setSpacing(8)
        
        edit_btn = QPushButton("✏️ Edit")
        edit_btn.clicked.connect(self._on_edit_selected)
        edit_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {SECONDARY};
            }}
        """)
        edit_btns.addWidget(edit_btn)
        
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.clicked.connect(self._on_delete_selected)
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DANGER};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: #DC2626;
            }}
        """)
        edit_btns.addWidget(delete_btn)
        
        edit_btns.addStretch()
        details_layout.addLayout(edit_btns)
        
        details_group.setLayout(details_layout)
        layout.addWidget(details_group, 1)
        
        return widget
    
    def _create_table_view_tab(self) -> QWidget:
        """Create table view tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        
        self.action_table = QTableWidget()
        self.action_table.setColumnCount(5)
        self.action_table.setHorizontalHeaderLabels([
            "Type", "Details", "Window", "Timestamp", "Actions"
        ])
        self.action_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.action_table.setStyleSheet(f"""
            QTableWidget {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                gridline-color: {BORDER};
            }}
            QTableWidget::item {{
                padding: 8px;
            }}
            QTableWidget::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
            QHeaderView::section {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                padding: 10px;
                border: none;
                font-weight: 600;
            }}
        """)
        layout.addWidget(self.action_table)
        
        return widget
    
    def _create_json_view_tab(self) -> QWidget:
        """Create JSON view tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        
        self.json_text = QTextEdit()
        self.json_text.setReadOnly(True)
        self.json_text.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 10px;
                font-family: 'Consolas', monospace;
                font-size: 9pt;
            }}
        """)
        layout.addWidget(self.json_text)
        
        # Copy button
        copy_btn = QPushButton("📋 Copy JSON")
        copy_btn.clicked.connect(self._on_copy_json)
        copy_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {SECONDARY};
            }}
        """)
        layout.addWidget(copy_btn)
        
        return widget
    
    def _on_start_monitoring(self):
        """Start monitoring"""
        if not self.monitor:
            QMessageBox.critical(self, "Error", 
                "Monitor not available. Please check installation.")
            return
        
        reply = QMessageBox.warning(self, "⚠️ Privacy Warning",
            "This will record ALL computer activities:\n\n"
            "• All keyboard inputs (including passwords)\n"
            "• All mouse movements and clicks\n"
            "• Screenshots every 30 seconds\n"
            "• All active applications\n\n"
            "Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        try:
            # Apply settings
            if hasattr(self.monitor, 'screenshot_enabled'):
                self.monitor.screenshot_enabled = self.screenshot_checkbox.isChecked()
            
            session_id = self.monitor.start_monitoring()
            self.is_monitoring = True
            
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            
            self.live_indicator.setText("🔴 LIVE")
            self.live_indicator.setStyleSheet("""
                background: rgba(220, 38, 38, 0.3);
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: bold;
            """)
            
            self.session_label.setText(f"Session: {session_id}")
            
            # Clear previous data
            self.actions = []
            self.action_list.clear()
            self.action_table.setRowCount(0)
            
            # Start update timer
            self.update_timer.start(1000)
            
            print(f"✅ Monitoring started: {session_id}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start monitoring:\n{e}")
    
    def _on_stop_monitoring(self):
        """Stop monitoring"""
        if not self.monitor or not self.is_monitoring:
            return
        
        try:
            result = self.monitor.stop_monitoring()
            self.is_monitoring = False
            
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            
            self.live_indicator.setText("⚫ Stopped")
            self.live_indicator.setStyleSheet("""
                background: rgba(0, 0, 0, 0.3);
                color: white;
                padding: 10px 20px;
                border-radius: 8px;
            """)
            
            self.update_timer.stop()
            
            QMessageBox.information(self, "Recording Stopped",
                f"Recording completed!\n\n"
                f"Total actions: {result.get('total_actions', 0)}\n"
                f"Duration: {result.get('duration', 0):.2f} seconds")
            
            print(f"✅ Monitoring stopped")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to stop monitoring:\n{e}")
    
    def _on_new_action(self, action: Dict[str, Any]):
        """Handle new action from monitor"""
        self.actions.append(action)
        
        # Add to list view
        action_type = action.get("type", "unknown")
        icon = self._get_action_icon(action_type)
        summary = self._get_action_summary(action)
        
        item = QListWidgetItem(f"{icon} {summary}")
        item.setData(Qt.ItemDataRole.UserRole, action)
        
        # Color coding
        if action_type == "text_input":
            item.setForeground(QBrush(QColor("#10B981")))
        elif action_type == "mouse_click":
            item.setForeground(QBrush(QColor("#3B82F6")))
        elif action_type == "key_press":
            item.setForeground(QBrush(QColor("#F59E0B")))
        
        self.action_list.addItem(item)
        
        # Add to table view
        self._add_table_row(action)
        
        # Auto-scroll
        if self.autoscroll_checkbox.isChecked():
            self.action_list.scrollToBottom()
            self.action_table.scrollToBottom()
        
        # Update JSON view
        self._update_json_view()
    
    def _add_table_row(self, action: Dict[str, Any]):
        """Add row to table view"""
        row = self.action_table.rowCount()
        self.action_table.insertRow(row)
        
        # Type
        self.action_table.setItem(row, 0, 
            QTableWidgetItem(action.get("type", "")))
        
        # Details
        details = self._get_action_summary(action)
        self.action_table.setItem(row, 1, 
            QTableWidgetItem(details))
        
        # Window
        window = action.get("active_window", {})
        window_str = window.get("app", "N/A") if isinstance(window, dict) else "N/A"
        self.action_table.setItem(row, 2, 
            QTableWidgetItem(window_str))
        
        # Timestamp
        timestamp = action.get("timestamp", "")
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime("%H:%M:%S")
            except:
                time_str = timestamp
        else:
            time_str = ""
        self.action_table.setItem(row, 3, 
            QTableWidgetItem(time_str))
        
        # Actions (buttons would go here - simplified for now)
        self.action_table.setItem(row, 4, 
            QTableWidgetItem(""))
    
    def _update_json_view(self):
        """Update JSON view"""
        try:
            json_str = json.dumps(self.actions, indent=2, ensure_ascii=False)
            self.json_text.setPlainText(json_str)
        except Exception as e:
            self.json_text.setPlainText(f"Error: {e}")
    
    def _on_action_selected(self, item: QListWidgetItem):
        """Handle action selection"""
        action = item.data(Qt.ItemDataRole.UserRole)
        if action:
            json_str = json.dumps(action, indent=2, ensure_ascii=False)
            self.details_text.setPlainText(json_str)
    
    def _on_action_double_clicked(self, item: QListWidgetItem):
        """Handle double-click to edit"""
        self._on_edit_selected()
    
    def _on_edit_selected(self):
        """Edit selected action"""
        current_item = self.action_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "No Selection", "Please select an action to edit.")
            return
        
        action = current_item.data(Qt.ItemDataRole.UserRole)
        if not action:
            return
        
        dialog = ActivityEditDialog(action, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_action = dialog.get_updated_action()
            
            # Update in list
            current_row = self.action_list.currentRow()
            self.actions[current_row] = updated_action
            
            # Update display
            summary = self._get_action_summary(updated_action)
            icon = self._get_action_icon(updated_action.get("type", ""))
            current_item.setText(f"{icon} {summary}")
            current_item.setData(Qt.ItemDataRole.UserRole, updated_action)
            
            # Update table
            self._rebuild_table()
            
            # Update JSON
            self._update_json_view()
            
            self.action_updated.emit(current_row, updated_action)
            
            QMessageBox.information(self, "Success", "Action updated successfully!")
    
    def _on_delete_selected(self):
        """Delete selected action"""
        current_item = self.action_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "No Selection", "Please select an action to delete.")
            return
        
        reply = QMessageBox.question(self, "Confirm Delete",
            "Are you sure you want to delete this action?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            current_row = self.action_list.currentRow()
            
            # Remove from data
            del self.actions[current_row]
            
            # Remove from list
            self.action_list.takeItem(current_row)
            
            # Rebuild table
            self._rebuild_table()
            
            # Update JSON
            self._update_json_view()
            
            self.action_deleted.emit(current_row)
    
    def _rebuild_table(self):
        """Rebuild table view"""
        self.action_table.setRowCount(0)
        for action in self.actions:
            self._add_table_row(action)
    
    def _on_clear_actions(self):
        """Clear all actions"""
        if not self.actions:
            return
        
        reply = QMessageBox.question(self, "Confirm Clear",
            f"Clear all {len(self.actions)} actions?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.actions = []
            self.action_list.clear()
            self.action_table.setRowCount(0)
            self.json_text.clear()
            self.details_text.clear()
    
    def _on_save_recording(self):
        """Save recording to file"""
        if not self.actions:
            QMessageBox.warning(self, "No Data", "No actions to save.")
            return
        
        try:
            if self.monitor:
                filepath = self.monitor.save_to_file()
                QMessageBox.information(self, "Saved",
                    f"Recording saved successfully!\n\n{filepath}")
            else:
                # Manual save
                from pathlib import Path
                output_dir = Path("logs/system_recordings")
                output_dir.mkdir(parents=True, exist_ok=True)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filepath = output_dir / f"recording_{timestamp}.json"
                
                data = {
                    "timestamp": datetime.now().isoformat(),
                    "total_actions": len(self.actions),
                    "actions": self.actions
                }
                
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                
                QMessageBox.information(self, "Saved",
                    f"Recording saved!\n\n{filepath}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save:\n{e}")
    
    def _on_copy_json(self):
        """Copy JSON to clipboard"""
        from PyQt6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(self.json_text.toPlainText())
        QMessageBox.information(self, "Copied", "JSON copied to clipboard!")
    
    def _update_stats(self):
        """Update statistics"""
        if not self.monitor:
            return
        
        try:
            status = self.monitor.get_status()
            
            duration = int(status.get('duration', 0))
            hours = duration // 3600
            minutes = (duration % 3600) // 60
            seconds = duration % 60
            
            self.duration_label.setText(f"Duration: {hours:02d}:{minutes:02d}:{seconds:02d}")
            self.total_actions_label.setText(f"Total Actions: {len(self.actions)}")
            
            # Breakdown
            breakdown = {}
            for action in self.actions:
                action_type = action.get("type", "unknown")
                breakdown[action_type] = breakdown.get(action_type, 0) + 1
            
            breakdown_str = ", ".join([f"{k}: {v}" for k, v in sorted(breakdown.items())])
            self.actions_breakdown_label.setText(f"Breakdown: {breakdown_str}")
            
        except Exception as e:
            print(f"❌ Stats update error: {e}")
    
    def _get_action_icon(self, action_type: str) -> str:
        """Get icon for action type"""
        icons = {
            "text_input": "⌨️",
            "key_press": "🔑",
            "mouse_click": "🖱️",
            "mouse_move": "↔️",
            "mouse_scroll": "🔄",
            "screenshot": "📸",
            "session_start": "▶️",
            "session_end": "⏹️",
            "navigate": "🌐",
            "wait": "⏱️"
        }
        return icons.get(action_type, "📝")
    
    def _get_action_summary(self, action: Dict[str, Any]) -> str:
        """Get action summary text"""
        action_type = action.get("type", "unknown")
        
        if action_type == "text_input":
            text = action.get("text", "")
            return f"Text: {text[:50]}..." if len(text) > 50 else f"Text: {text}"
        
        elif action_type == "key_press":
            return f"Key: {action.get('key', 'N/A')}"
        
        elif action_type == "mouse_click":
            x, y = action.get('x', 0), action.get('y', 0)
            button = action.get('button', 'left')
            return f"Click [{button}] at ({x}, {y})"
        
        elif action_type == "mouse_move":
            x, y = action.get('x', 0), action.get('y', 0)
            return f"Move to ({x}, {y})"
        
        elif action_type == "mouse_scroll":
            direction = action.get('direction', 'N/A')
            return f"Scroll {direction}"
        
        elif action_type == "screenshot":
            path = action.get('path', 'N/A')
            return f"Screenshot: {Path(path).name if path != 'N/A' else 'N/A'}"
        
        elif action_type in ["session_start", "session_end"]:
            return f"{action_type.replace('_', ' ').title()}"
        
        return action_type
