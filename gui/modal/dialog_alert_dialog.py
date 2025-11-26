from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox
)

class DialogAlertDialog(QDialog):
    """Node: Dialog/Alert — thao tác với dialog và alert trong browser."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Dialog/Alert")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Dialog type ---
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Alert", "Confirm", "Prompt", "BeforeUnload", "Custom dialog"])
        self.type_combo.setCurrentText("Alert")
        opt_layout.addRow("Dialog type", self.type_combo)

        # --- Action ---
        self.action_combo = QComboBox()
        self.action_combo.addItems(["Accept", "Dismiss", "Wait for dialog", "Check if present"])
        self.action_combo.setCurrentText("Accept")
        opt_layout.addRow("Action", self.action_combo)

        # --- Response text (for Prompt dialogs) ---
        response_layout = QHBoxLayout()
        self.response_input = QLineEdit("")
        self.response_input.setPlaceholderText("Text to enter in prompt dialog")
        self.response_var_btn = QPushButton("{x}")
        self.response_var_btn.setFixedWidth(40)
        response_layout.addWidget(self.response_input)
        response_layout.addWidget(self.response_var_btn)
        opt_layout.addRow("Response text (for Prompt)", response_layout)

        # --- Expected message (optional) ---
        message_layout = QHBoxLayout()
        self.message_input = QLineEdit("")
        self.message_input.setPlaceholderText("Expected dialog message (leave empty to match any)")
        self.message_var_btn = QPushButton("{x}")
        self.message_var_btn.setFixedWidth(40)
        message_layout.addWidget(self.message_input)
        message_layout.addWidget(self.message_var_btn)
        opt_layout.addRow("Expected message", message_layout)

        # Behavior: toggle inputs based on action and type
        self.type_combo.currentTextChanged.connect(self._toggle_inputs)
        self.action_combo.currentTextChanged.connect(self._toggle_inputs)
        self._toggle_inputs()  # default state

        opt_tab.setLayout(opt_layout)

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
        """Bật/tắt input tùy theo type và action."""
        dialog_type = self.type_combo.currentText()
        action = self.action_combo.currentText()

        # Enable/disable response text based on dialog type and action
        is_prompt = dialog_type == "Prompt"
        is_accept_action = action in ["Accept", "Wait for dialog"]

        self.response_input.setEnabled(is_prompt and is_accept_action)
        self.response_var_btn.setEnabled(is_prompt and is_accept_action)

        # Update placeholders
        if action == "Wait for dialog":
            self.message_input.setPlaceholderText("Expected dialog message (required for waiting)")
        elif action == "Check if present":
            self.message_input.setPlaceholderText("Dialog message to check for presence")
        else:
            self.message_input.setPlaceholderText("Expected dialog message (leave empty to match any)")

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "dialog_type": self.type_combo.currentText(),
            "action": self.action_combo.currentText(),
            "response_text": self.response_input.text().strip(),
            "expected_message": self.message_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.type_combo.setCurrentText(data.get("dialog_type", "Alert"))
        self.action_combo.setCurrentText(data.get("action", "Accept"))
        self.response_input.setText(str(data.get("response_text", "")))
        self.message_input.setText(str(data.get("expected_message", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))
        self._toggle_inputs()