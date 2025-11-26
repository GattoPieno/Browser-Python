"""
Activity Detail Dialog - View and Edit Live Activity Information
"""
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QGroupBox, QFormLayout, QLineEdit, QSpinBox,
    QTabWidget, QWidget
)
from gui.styles import PRIMARY, SUCCESS, DANGER, BG_DARK, BG_MEDIUM, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY, BORDER
import json


class ActivityDetailDialog(QDialog):
    """Dialog to view and edit activity node details"""
    
    def __init__(self, node, parent=None):
        super().__init__(parent)
        self.node = node
        self.original_params = node.params.copy() if hasattr(node, 'params') else {}
        
        self.setWindowTitle(f"Activity Details - {node.title}")
        self.setMinimumSize(700, 600)
        self.setStyleSheet(f"""
            QDialog {{
                background: {BG_DARK};
            }}
            QLabel {{
                color: {TEXT_PRIMARY};
            }}
            QLineEdit, QSpinBox, QTextEdit {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 4px;
                padding: 8px;
                font-size: 10pt;
            }}
            QLineEdit:focus, QSpinBox:focus, QTextEdit:focus {{
                border: 2px solid {PRIMARY};
            }}
            QPushButton {{
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 10pt;
            }}
            QGroupBox {{
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER};
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                font-weight: bold;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
            QTabWidget::pane {{
                border: 1px solid {BORDER};
                background: {BG_MEDIUM};
            }}
            QTabBar::tab {{
                background: {CARD_BG};
                color: {TEXT_SECONDARY};
                padding: 10px 20px;
                border: 1px solid {BORDER};
                border-bottom: none;
            }}
            QTabBar::tab:selected {{
                background: {PRIMARY};
                color: white;
            }}
        """)
        
        self._init_ui()
        self._load_data()
        
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel(f"📋 {self.node.title}")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PRIMARY}; padding: 10px;")
        layout.addWidget(title)
        
        # Tab widget for different views
        self.tabs = QTabWidget()
        
        # Tab 1: Activity Info
        info_tab = self._create_info_tab()
        self.tabs.addTab(info_tab, "📊 Information")
        
        # Tab 2: Edit Data
        edit_tab = self._create_edit_tab()
        self.tabs.addTab(edit_tab, "✏️ Edit")
        
        # Tab 3: Raw JSON
        json_tab = self._create_json_tab()
        self.tabs.addTab(json_tab, "📝 JSON")
        
        layout.addWidget(self.tabs)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_btn = QPushButton("💾 Save Changes")
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background: {SUCCESS};
                color: white;
            }}
            QPushButton:hover {{
                background: #27ae60;
            }}
        """)
        save_btn.clicked.connect(self._save_changes)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DANGER};
                color: white;
            }}
            QPushButton:hover {{
                background: #c0392b;
            }}
        """)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
    def _create_info_tab(self):
        """Create information display tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Activity Type
        type_group = QGroupBox("🎯 Activity Type")
        type_layout = QFormLayout()
        
        activity_type = getattr(self.node, 'data', lambda x: 'Unknown')(0)
        if not activity_type or activity_type == 'Unknown':
            # Try to determine from node_type
            type_mapping = {
                'start': '▶️ Session Start',
                'stop': '⏹️ Session Stop',
                'keyboard': '⌨️ Keyboard Input',
                'mouse_click': '🖱️ Mouse Click',
                'mouse_scroll': '🖱️ Mouse Scroll',
                'window_change': '🪟 Window Switch'
            }
            activity_type = type_mapping.get(self.node.node_type, 'Unknown')
        
        type_label = QLabel(activity_type)
        type_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        type_label.setStyleSheet(f"color: {PRIMARY};")
        type_layout.addRow("Type:", type_label)
        
        title_label = QLabel(self.node.title)
        title_label.setStyleSheet(f"color: {TEXT_PRIMARY};")
        type_layout.addRow("Title:", title_label)
        
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)
        
        # Activity Data
        data_group = QGroupBox("📊 Activity Data")
        data_layout = QFormLayout()
        
        if hasattr(self.node, 'params') and self.node.params:
            for key, value in self.node.params.items():
                label = QLabel(str(value))
                label.setStyleSheet(f"color: {TEXT_PRIMARY};")
                label.setWordWrap(True)
                data_layout.addRow(f"{key.title()}:", label)
        else:
            no_data = QLabel("No additional data")
            no_data.setStyleSheet(f"color: {TEXT_SECONDARY};")
            data_layout.addRow(no_data)
        
        data_group.setLayout(data_layout)
        layout.addWidget(data_group)
        
        # Position Info
        pos_group = QGroupBox("📍 Position")
        pos_layout = QFormLayout()
        
        x_label = QLabel(f"{int(self.node.pos().x())}")
        y_label = QLabel(f"{int(self.node.pos().y())}")
        x_label.setStyleSheet(f"color: {TEXT_PRIMARY};")
        y_label.setStyleSheet(f"color: {TEXT_PRIMARY};")
        
        pos_layout.addRow("X:", x_label)
        pos_layout.addRow("Y:", y_label)
        
        pos_group.setLayout(pos_layout)
        layout.addWidget(pos_group)
        
        layout.addStretch()
        
        return widget
        
    def _create_edit_tab(self):
        """Create edit tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)
        
        # Editable fields
        edit_group = QGroupBox("✏️ Edit Activity Data")
        edit_layout = QFormLayout()
        
        # Title
        self.title_edit = QLineEdit(self.node.title)
        edit_layout.addRow("Title:", self.title_edit)
        
        # Editable params
        self.param_edits = {}
        if hasattr(self.node, 'params') and self.node.params:
            for key, value in self.node.params.items():
                if isinstance(value, (str, int, float)):
                    if isinstance(value, int):
                        edit_widget = QSpinBox()
                        edit_widget.setRange(-999999, 999999)
                        edit_widget.setValue(value)
                    else:
                        edit_widget = QLineEdit(str(value))
                    
                    self.param_edits[key] = edit_widget
                    edit_layout.addRow(f"{key.title()}:", edit_widget)
        
        edit_group.setLayout(edit_layout)
        layout.addWidget(edit_group)
        
        # Position edit
        pos_group = QGroupBox("📍 Move Node")
        pos_layout = QFormLayout()
        
        self.x_edit = QSpinBox()
        self.x_edit.setRange(-9999, 9999)
        self.x_edit.setValue(int(self.node.pos().x()))
        pos_layout.addRow("X:", self.x_edit)
        
        self.y_edit = QSpinBox()
        self.y_edit.setRange(-9999, 9999)
        self.y_edit.setValue(int(self.node.pos().y()))
        pos_layout.addRow("Y:", self.y_edit)
        
        pos_group.setLayout(pos_layout)
        layout.addWidget(pos_group)
        
        # Instructions
        instructions = QLabel(
            "💡 Tip: You can edit the activity data here.\n"
            "Click 'Save Changes' to apply your modifications."
        )
        instructions.setStyleSheet(f"""
            color: {TEXT_SECONDARY};
            background: {CARD_BG};
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid {PRIMARY};
        """)
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        layout.addStretch()
        
        return widget
        
    def _create_json_tab(self):
        """Create JSON view tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # JSON text edit
        self.json_edit = QTextEdit()
        self.json_edit.setFont(QFont("Consolas", 10))
        self.json_edit.setStyleSheet(f"""
            QTextEdit {{
                background: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid {BORDER};
                border-radius: 4px;
                padding: 10px;
            }}
        """)
        
        layout.addWidget(self.json_edit)
        
        # Copy button
        copy_btn = QPushButton("📋 Copy JSON")
        copy_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
            }}
            QPushButton:hover {{
                background: #2563eb;
            }}
        """)
        copy_btn.clicked.connect(self._copy_json)
        layout.addWidget(copy_btn)
        
        return widget
        
    def _load_data(self):
        """Load node data into JSON view"""
        data = {
            'title': self.node.title,
            'type': self.node.node_type,
            'position': {
                'x': int(self.node.pos().x()),
                'y': int(self.node.pos().y())
            },
            'params': self.node.params if hasattr(self.node, 'params') else {}
        }
        
        json_str = json.dumps(data, indent=2, ensure_ascii=False)
        self.json_edit.setPlainText(json_str)
        
    def _copy_json(self):
        """Copy JSON to clipboard"""
        from PyQt6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(self.json_edit.toPlainText())
        
        # Show feedback
        original_text = self.json_edit.toPlainText()
        self.json_edit.setPlainText("✅ Copied to clipboard!\n\n" + original_text)
        
        # Restore after 1 second
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(1000, lambda: self.json_edit.setPlainText(original_text))
        
    def _save_changes(self):
        """Save changes to node"""
        # Update title
        self.node.title = self.title_edit.text()
        
        # Update params
        if hasattr(self.node, 'params'):
            for key, widget in self.param_edits.items():
                if isinstance(widget, QSpinBox):
                    self.node.params[key] = widget.value()
                else:
                    self.node.params[key] = widget.text()
        
        # Update position
        self.node.setPos(self.x_edit.value(), self.y_edit.value())
        
        # Update node visual
        self.node.update()
        
        self.accept()
