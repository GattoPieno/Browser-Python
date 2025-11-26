from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QTextEdit, QTabWidget, QWidget, QPushButton,
    QCheckBox, QSpinBox, QGroupBox, QFormLayout
)

from PyQt6.QtGui import QFont

class StopDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("🛑 Stop Flow Configuration")
        self.setModal(True)
        self.resize(600, 500)

        # Initialize data
        self.data = data or {}

        # Create tab widget
        tab_widget = QTabWidget()

        # Options tab
        options_tab = QWidget()
        options_layout = QVBoxLayout(options_tab)

        # Stop reason group
        reason_group = QGroupBox("Stop Configuration")
        reason_layout = QFormLayout()

        self.reason_combo = QComboBox()
        self.reason_combo.addItems([
            "Normal completion",
            "Error condition",
            "User cancellation",
            "Timeout reached",
            "Resource limit exceeded",
            "Custom reason"
        ])
        self.reason_combo.setCurrentText(self.data.get('reason', 'Normal completion'))
        reason_layout.addRow("Stop Reason:", self.reason_combo)

        self.custom_reason_edit = QLineEdit()
        self.custom_reason_edit.setText(self.data.get('custom_reason', ''))
        self.custom_reason_edit.setPlaceholderText("Enter custom stop reason...")
        reason_layout.addRow("Custom Reason:", self.custom_reason_edit)

        self.exit_code_spin = QSpinBox()
        self.exit_code_spin.setRange(0, 255)
        self.exit_code_spin.setValue(self.data.get('exit_code', 0))
        reason_layout.addRow("Exit Code:", self.exit_code_spin)

        reason_group.setLayout(reason_layout)
        options_layout.addWidget(reason_group)

        # Message group
        message_group = QGroupBox("Display Message")
        message_layout = QVBoxLayout()

        self.show_message_check = QCheckBox("Show stop message to user")
        self.show_message_check.setChecked(self.data.get('show_message', True))
        message_layout.addWidget(self.show_message_check)

        self.message_edit = QTextEdit()
        self.message_edit.setPlainText(self.data.get('message', 'Flow execution stopped'))
        self.message_edit.setMaximumHeight(80)
        message_layout.addWidget(self.message_edit)

        message_group.setLayout(message_layout)
        options_layout.addWidget(message_group)

        # Cleanup options group
        cleanup_group = QGroupBox("Cleanup Options")
        cleanup_layout = QVBoxLayout()

        self.keep_browser_open_check = QCheckBox("Keep browser open after stopping")
        self.keep_browser_open_check.setChecked(self.data.get('keep_browser_open', False))
        cleanup_layout.addWidget(self.keep_browser_open_check)

        self.close_browser_check = QCheckBox("Close browser after stopping")
        self.close_browser_check.setChecked(self.data.get('close_browser', True))
        cleanup_layout.addWidget(self.close_browser_check)

        self.cleanup_temp_check = QCheckBox("Clean up temporary files")
        self.cleanup_temp_check.setChecked(self.data.get('cleanup_temp', True))
        cleanup_layout.addWidget(self.cleanup_temp_check)

        self.save_state_check = QCheckBox("Save current state before stopping")
        self.save_state_check.setChecked(self.data.get('save_state', False))
        cleanup_layout.addWidget(self.save_state_check)

        cleanup_group.setLayout(cleanup_layout)
        options_layout.addWidget(cleanup_group)

        options_layout.addStretch()

        # Settings tab
        settings_tab = QWidget()
        settings_layout = QVBoxLayout(settings_tab)

        # Variable insertion buttons
        var_group = QGroupBox("Variable Insertion")
        var_layout = QHBoxLayout()

        insert_buttons = [
            ("{x}", "Mouse X coordinate"),
            ("{y}", "Mouse Y coordinate"),
            ("{url}", "Current URL"),
            ("{title}", "Page title"),
            ("{timestamp}", "Current timestamp"),
            ("{random}", "Random value")
        ]

        for var, tooltip in insert_buttons:
            btn = QPushButton(var)
            btn.setToolTip(f"Insert {tooltip}")
            btn.setMaximumWidth(60)
            btn.clicked.connect(lambda checked, v=var: self.insert_variable(v))
            var_layout.addWidget(btn)

        var_layout.addStretch()
        var_group.setLayout(var_layout)
        settings_layout.addWidget(var_group)

        # Advanced settings
        advanced_group = QGroupBox("Advanced Settings")
        advanced_layout = QFormLayout()

        self.force_stop_check = QCheckBox("Force immediate stop (skip cleanup)")
        self.force_stop_check.setChecked(self.data.get('force_stop', False))
        advanced_layout.addRow(self.force_stop_check)

        self.log_stop_check = QCheckBox("Log stop event to file")
        self.log_stop_check.setChecked(self.data.get('log_stop', True))
        advanced_layout.addRow(self.log_stop_check)

        advanced_group.setLayout(advanced_layout)
        settings_layout.addWidget(advanced_group)

        settings_layout.addStretch()

        # Note tab
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)

        note_label = QLabel("Notes:")
        note_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        note_layout.addWidget(note_label)

        self.note_edit = QTextEdit()
        self.note_edit.setPlainText(self.data.get('note', ''))
        self.note_edit.setPlaceholderText("Add notes about this stop node...")
        note_layout.addWidget(self.note_edit)

        # Add tabs
        tab_widget.addTab(options_tab, "Options")
        tab_widget.addTab(settings_tab, "Settings")
        tab_widget.addTab(note_tab, "Note")

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.addWidget(tab_widget)

        # Buttons
        button_layout = QHBoxLayout()

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        save_btn.setStyleSheet("""
            QPushButton {
                background: #10B981;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #059669;
            }
        """)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: #6B7280;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #4B5563;
            }
        """)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)

        # Connect signals
        self.reason_combo.currentTextChanged.connect(self.on_reason_changed)
        self.on_reason_changed(self.reason_combo.currentText())

    def on_reason_changed(self, reason):
        """Enable/disable custom reason field based on selection"""
        self.custom_reason_edit.setEnabled(reason == "Custom reason")

    def insert_variable(self, variable):
        """Insert variable into the currently focused text field"""
        focused_widget = self.focusWidget()
        if isinstance(focused_widget, QLineEdit):
            focused_widget.insert(variable)
        elif isinstance(focused_widget, QTextEdit):
            focused_widget.insertPlainText(variable)

    def get_data(self):
        """Get the configured data"""
        return {
            'reason': self.reason_combo.currentText(),
            'custom_reason': self.custom_reason_edit.text(),
            'exit_code': self.exit_code_spin.value(),
            'show_message': self.show_message_check.isChecked(),
            'message': self.message_edit.toPlainText(),
            'keep_browser_open': self.keep_browser_open_check.isChecked(),
            'close_browser': self.close_browser_check.isChecked(),
            'cleanup_temp': self.cleanup_temp_check.isChecked(),
            'save_state': self.save_state_check.isChecked(),
            'force_stop': self.force_stop_check.isChecked(),
            'log_stop': self.log_stop_check.isChecked(),
            'note': self.note_edit.toPlainText()
        }

    def set_data(self, data):
        """Set the dialog data"""
        self.data = data
        self.reason_combo.setCurrentText(data.get('reason', 'Normal completion'))
        self.custom_reason_edit.setText(data.get('custom_reason', ''))
        self.exit_code_spin.setValue(data.get('exit_code', 0))
        self.show_message_check.setChecked(data.get('show_message', True))
        self.message_edit.setPlainText(data.get('message', 'Flow execution stopped'))
        self.keep_browser_open_check.setChecked(data.get('keep_browser_open', False))
        self.close_browser_check.setChecked(data.get('close_browser', True))
        self.cleanup_temp_check.setChecked(data.get('cleanup_temp', True))
        self.save_state_check.setChecked(data.get('save_state', False))
        self.force_stop_check.setChecked(data.get('force_stop', False))
        self.log_stop_check.setChecked(data.get('log_stop', True))
        self.note_edit.setPlainText(data.get('note', ''))