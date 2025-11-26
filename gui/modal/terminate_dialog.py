from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox
)

class TerminateDialog(QDialog):
    """Node: Terminate — dừng thực thi flow."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Terminate")
        self.resize(600, 400)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QVBoxLayout(opt_tab)
        opt_layout.setSpacing(15)

        # --- Termination reason ---
        reason_group = QGroupBox("Termination Settings")
        reason_layout = QFormLayout(reason_group)

        self.reason_combo = QComboBox()
        self.reason_combo.addItems([
            "Normal completion",
            "Error condition",
            "Timeout reached",
            "User cancellation",
            "Custom reason"
        ])
        self.reason_combo.setCurrentText("Normal completion")
        reason_layout.addRow("Termination reason", self.reason_combo)

        # Custom reason input
        custom_layout = QHBoxLayout()
        self.custom_reason_input = QLineEdit("")
        self.custom_reason_input.setPlaceholderText("Enter custom termination reason")
        self.custom_var_btn = QPushButton("{x}")
        self.custom_var_btn.setFixedWidth(40)
        custom_layout.addWidget(self.custom_reason_input)
        custom_layout.addWidget(self.custom_var_btn)
        reason_layout.addRow("Custom reason", custom_layout)

        # Exit code
        exit_layout = QHBoxLayout()
        self.exit_code_input = QLineEdit("0")
        self.exit_code_input.setPlaceholderText("Exit code (0 for success, non-zero for error)")
        self.exit_var_btn = QPushButton("{x}")
        self.exit_var_btn.setFixedWidth(40)
        exit_layout.addWidget(self.exit_code_input)
        exit_layout.addWidget(self.exit_var_btn)
        reason_layout.addRow("Exit code", exit_layout)

        opt_layout.addWidget(reason_group)

        # --- Cleanup options ---
        cleanup_group = QGroupBox("Cleanup Options")
        cleanup_layout = QVBoxLayout(cleanup_group)

        self.close_browser_check = QRadioButton("Close browser after termination")
        self.close_browser_check.setChecked(True)
        self.keep_browser_check = QRadioButton("Keep browser open")
        self.cleanup_tabs_check = QRadioButton("Close all tabs except main")
        self.cleanup_tabs_check.setChecked(True)

        cleanup_layout.addWidget(self.close_browser_check)
        cleanup_layout.addWidget(self.keep_browser_check)
        cleanup_layout.addWidget(self.cleanup_tabs_check)

        opt_layout.addWidget(cleanup_group)

        # Behavior: toggle inputs based on reason
        self.reason_combo.currentTextChanged.connect(self._toggle_inputs)
        self._toggle_inputs()  # default state

        # ========== TAB 2: SETTINGS ==========
        set_tab = QWidget()
        set_tab_layout = QVBoxLayout(set_tab)
        set_tab_layout.setContentsMargins(8, 8, 8, 8)
        set_tab_layout.setSpacing(12)

        # Settings group with border and rounded corners
        settings_group = QGroupBox()
        settings_group.setStyleSheet("QGroupBox { border: 1px solid #d3d3d3; border-radius: 8px; margin-top: 8px; background: #fafbfc; } ")
        settings_layout = QFormLayout(settings_group)
        settings_layout.setSpacing(16)
        settings_layout.setContentsMargins(12, 12, 12, 12)

        # Sleep time (seconds) before run
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_input.setMinimumHeight(32)
        self.sleep_var_btn = QPushButton("{x}")
        self.sleep_var_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_var_btn)
        settings_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)

        # Timeout (seconds) runtime for this node
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_input.setMinimumHeight(32)
        self.timeout_var_btn = QPushButton("{x}")
        self.timeout_var_btn.setFixedWidth(40)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_var_btn)
        settings_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)

        # Result after run
        result_group = QGroupBox()
        result_group.setStyleSheet("QGroupBox { border: 1px solid #e0e0e0; border-radius: 6px; margin-top: 8px; background: #fff; } ")
        result_layout = QHBoxLayout()
        result_layout.setSpacing(40)
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        self.success_radio.setChecked(True)
        result_layout.addWidget(self.success_radio)
        result_layout.addWidget(self.fail_radio)
        result_group.setLayout(result_layout)
        settings_layout.addRow("Result after run", result_group)

        set_tab_layout.addWidget(settings_group)

        # ========== TAB 3: NOTE ==========
        note_tab = QWidget()
        note_layout = QVBoxLayout()
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Write note for this node...")
        note_layout.addWidget(self.note_edit)
        note_tab.setLayout(note_layout)

        # ---------- Add Tabs ----------
        self.tabs.addTab(opt_tab, "Options")
        self.tabs.addTab(set_tab, "Settings")
        self.tabs.addTab(note_tab, "Note")

        # ---------- Buttons ----------
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    # ---------- Logic ----------
    def _toggle_inputs(self):
        """Bật/tắt input tùy theo termination reason."""
        reason = self.reason_combo.currentText()

        # Enable/disable custom reason input
        is_custom = reason == "Custom reason"
        self.custom_reason_input.setEnabled(is_custom)
        self.custom_var_btn.setEnabled(is_custom)

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "termination_reason": self.reason_combo.currentText(),
            "custom_reason": self.custom_reason_input.text().strip(),
            "exit_code": self.exit_code_input.text().strip(),
            "close_browser": self.close_browser_check.isChecked(),
            "keep_browser": self.keep_browser_check.isChecked(),
            "cleanup_tabs": self.cleanup_tabs_check.isChecked(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.reason_combo.setCurrentText(data.get("termination_reason", "Normal completion"))
        self.custom_reason_input.setText(str(data.get("custom_reason", "")))
        self.exit_code_input.setText(str(data.get("exit_code", "0")))
        self.close_browser_check.setChecked(data.get("close_browser", True))
        self.keep_browser_check.setChecked(data.get("keep_browser", False))
        self.cleanup_tabs_check.setChecked(data.get("cleanup_tabs", True))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))
        self._toggle_inputs()