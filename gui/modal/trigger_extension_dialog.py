from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox
)

class TriggerExtensionDialog(QDialog):
    """Node: Trigger Extension — thao tác với việc kích hoạt extension."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Trigger Extension")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Extension selection method ---
        self.method_combo = QComboBox()
        self.method_combo.addItems(["By ID", "By name", "By index"])
        self.method_combo.setCurrentText("By ID")
        opt_layout.addRow("Extension selection method", self.method_combo)

        # --- Extension identifier ---
        ext_layout = QHBoxLayout()
        self.ext_input = QLineEdit("")
        self.ext_input.setPlaceholderText("Extension ID, name, or index")
        self.ext_var_btn = QPushButton("{x}")
        self.ext_var_btn.setFixedWidth(40)
        ext_layout.addWidget(self.ext_input)
        ext_layout.addWidget(self.ext_var_btn)
        opt_layout.addRow("Extension identifier", ext_layout)

        # --- Trigger type ---
        self.trigger_combo = QComboBox()
        self.trigger_combo.addItems(["Send message", "Execute script", "Custom event"])
        self.trigger_combo.setCurrentText("Send message")
        opt_layout.addRow("Trigger type", self.trigger_combo)

        # --- Message/Script/Event data ---
        data_layout = QHBoxLayout()
        self.data_input = QLineEdit("")
        self.data_input.setPlaceholderText("Message data, script code, or event name")
        self.data_var_btn = QPushButton("{x}")
        self.data_var_btn.setFixedWidth(40)
        data_layout.addWidget(self.data_input)
        data_layout.addWidget(self.data_var_btn)
        opt_layout.addRow("Trigger data", data_layout)

        # Behavior: toggle inputs based on method and trigger type
        self.method_combo.currentTextChanged.connect(self._toggle_inputs)
        self.trigger_combo.currentTextChanged.connect(self._toggle_inputs)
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
        """Bật/tắt input tùy theo method và trigger type."""
        method = self.method_combo.currentText()
        trigger = self.trigger_combo.currentText()

        # Update extension identifier placeholder based on method
        if method == "By ID":
            self.ext_input.setPlaceholderText("Extension ID (e.g. abcdefghijklmnop)")
        elif method == "By name":
            self.ext_input.setPlaceholderText("Extension name (partial match supported)")
        else:  # By index
            self.ext_input.setPlaceholderText("Extension index (0-based)")

        # Update trigger data placeholder based on trigger type
        if trigger == "Send message":
            self.data_input.setPlaceholderText("JSON message to send to extension")
        elif trigger == "Execute script":
            self.data_input.setPlaceholderText("JavaScript code to execute in extension context")
        else:  # Custom event
            self.data_input.setPlaceholderText("Custom event name to dispatch")

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "method": self.method_combo.currentText(),
            "extension_identifier": self.ext_input.text().strip(),
            "trigger_type": self.trigger_combo.currentText(),
            "trigger_data": self.data_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.method_combo.setCurrentText(data.get("method", "By ID"))
        self.ext_input.setText(str(data.get("extension_identifier", "")))
        self.trigger_combo.setCurrentText(data.get("trigger_type", "Send message"))
        self.data_input.setText(str(data.get("trigger_data", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))
        self._toggle_inputs()