from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox, QCheckBox
)

class EmulateDialog(QDialog):
    """Node: Emulate — giả lập thiết bị và môi trường."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Emulate")
        self.resize(700, 450)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QVBoxLayout(opt_tab)
        opt_layout.setSpacing(15)

        # --- Device emulation ---
        device_group = QGroupBox("Device Emulation")
        device_layout = QFormLayout(device_group)

        self.device_combo = QComboBox()
        self.device_combo.addItems([
            "No emulation",
            "iPhone 12",
            "iPhone 13",
            "iPhone 14",
            "iPad",
            "iPad Pro",
            "Samsung Galaxy S21",
            "Samsung Galaxy S22",
            "Google Pixel 5",
            "Google Pixel 6",
            "Custom device"
        ])
        self.device_combo.setCurrentText("No emulation")
        device_layout.addRow("Device preset", self.device_combo)

        # Custom device settings (shown when Custom device is selected)
        custom_layout = QFormLayout()

        width_layout = QHBoxLayout()
        self.width_input = QLineEdit("1920")
        self.width_var_btn = QPushButton("{x}")
        self.width_var_btn.setFixedWidth(40)
        width_layout.addWidget(self.width_input)
        width_layout.addWidget(self.width_var_btn)
        custom_layout.addRow("Screen width", width_layout)

        height_layout = QHBoxLayout()
        self.height_input = QLineEdit("1080")
        self.height_var_btn = QPushButton("{x}")
        self.height_var_btn.setFixedWidth(40)
        height_layout.addWidget(self.height_input)
        height_layout.addWidget(self.height_var_btn)
        custom_layout.addRow("Screen height", height_layout)

        self.mobile_check = QCheckBox("Emulate mobile device")
        custom_layout.addRow("", self.mobile_check)

        device_layout.addRow("Custom settings", custom_layout)

        opt_layout.addWidget(device_group)

        # --- User Agent ---
        ua_group = QGroupBox("User Agent")
        ua_layout = QFormLayout(ua_group)

        self.ua_combo = QComboBox()
        self.ua_combo.addItems([
            "Default (no override)",
            "Chrome Desktop",
            "Firefox Desktop",
            "Safari Desktop",
            "Chrome Mobile",
            "Safari Mobile",
            "Custom"
        ])
        self.ua_combo.setCurrentText("Default (no override)")
        ua_layout.addRow("User Agent", self.ua_combo)

        ua_custom_layout = QHBoxLayout()
        self.ua_input = QLineEdit("")
        self.ua_input.setPlaceholderText("Enter custom user agent string")
        self.ua_var_btn = QPushButton("{x}")
        self.ua_var_btn.setFixedWidth(40)
        ua_custom_layout.addWidget(self.ua_input)
        ua_custom_layout.addWidget(self.ua_var_btn)
        ua_layout.addRow("Custom UA", ua_custom_layout)

        opt_layout.addWidget(ua_group)

        # --- Additional options ---
        options_group = QGroupBox("Additional Options")
        options_layout = QVBoxLayout(options_group)

        self.touch_check = QCheckBox("Emulate touch events")
        self.geolocation_check = QCheckBox("Override geolocation")
        self.timezone_check = QCheckBox("Override timezone")

        options_layout.addWidget(self.touch_check)
        options_layout.addWidget(self.geolocation_check)
        options_layout.addWidget(self.timezone_check)

        opt_layout.addWidget(options_group)

        # Behavior: toggle inputs based on selections
        self.device_combo.currentTextChanged.connect(self._toggle_inputs)
        self.ua_combo.currentTextChanged.connect(self._toggle_inputs)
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
        """Bật/tắt input tùy theo selections."""
        device = self.device_combo.currentText()
        ua = self.ua_combo.currentText()

        # Show custom device settings only for "Custom device"
        is_custom_device = device == "Custom device"
        self.width_input.setEnabled(is_custom_device)
        self.width_var_btn.setEnabled(is_custom_device)
        self.height_input.setEnabled(is_custom_device)
        self.height_var_btn.setEnabled(is_custom_device)
        self.mobile_check.setEnabled(is_custom_device)

        # Show custom UA input only for "Custom"
        is_custom_ua = ua == "Custom"
        self.ua_input.setEnabled(is_custom_ua)
        self.ua_var_btn.setEnabled(is_custom_ua)

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "device_preset": self.device_combo.currentText(),
            "custom_width": self.width_input.text().strip(),
            "custom_height": self.height_input.text().strip(),
            "emulate_mobile": self.mobile_check.isChecked(),
            "user_agent_preset": self.ua_combo.currentText(),
            "custom_user_agent": self.ua_input.text().strip(),
            "emulate_touch": self.touch_check.isChecked(),
            "override_geolocation": self.geolocation_check.isChecked(),
            "override_timezone": self.timezone_check.isChecked(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.device_combo.setCurrentText(data.get("device_preset", "No emulation"))
        self.width_input.setText(str(data.get("custom_width", "1920")))
        self.height_input.setText(str(data.get("custom_height", "1080")))
        self.mobile_check.setChecked(data.get("emulate_mobile", False))
        self.ua_combo.setCurrentText(data.get("user_agent_preset", "Default (no override)"))
        self.ua_input.setText(str(data.get("custom_user_agent", "")))
        self.touch_check.setChecked(data.get("emulate_touch", False))
        self.geolocation_check.setChecked(data.get("override_geolocation", False))
        self.timezone_check.setChecked(data.get("override_timezone", False))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))
        self._toggle_inputs()