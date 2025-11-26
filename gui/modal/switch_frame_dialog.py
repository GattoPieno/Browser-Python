from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox
)

class SwitchFrameDialog(QDialog):
    """Node: Switch Frame — thao tác với frame/iframe."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Switch Frame")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Frame type ---
        self.frame_combo = QComboBox()
        self.frame_combo.addItems(["Sub frame", "Main Frame"])
        self.frame_combo.setCurrentText("Sub frame")
        opt_layout.addRow("Frame", self.frame_combo)

        # --- Selector type (for Sub frame) ---
        self.selector_type_combo = QComboBox()
        self.selector_type_combo.addItems(["XPath", "CSS", "Text"])
        self.selector_type_combo.setCurrentText("CSS")
        opt_layout.addRow("Selector type", self.selector_type_combo)

        # --- Selector ---
        selector_layout = QHBoxLayout()
        self.selector_combo = QComboBox()
        self.selector_combo.setEditable(True)
        self.selector_combo.addItems(["PROFILE_ID", "PROFILE_NAME"])
        self.selector_combo.setCurrentText("")
        self.selector_combo.setPlaceholderText("Enter selector or choose from list")
        self.selector_var_btn = QPushButton("{x}")
        self.selector_var_btn.setFixedWidth(40)
        selector_layout.addWidget(self.selector_combo)
        selector_layout.addWidget(self.selector_var_btn)
        opt_layout.addRow("Selector", selector_layout)

        # Behavior: toggle inputs based on frame type
        self.frame_combo.currentTextChanged.connect(self._toggle_inputs)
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
        """Bật/tắt input tùy theo frame type."""
        frame_type = self.frame_combo.currentText()

        if frame_type == "Sub frame":
            self.selector_type_combo.setEnabled(True)
            self.selector_combo.setEnabled(True)
            self.selector_var_btn.setEnabled(True)
        else:  # Main Frame
            self.selector_type_combo.setEnabled(False)
            self.selector_combo.setEnabled(False)
            self.selector_var_btn.setEnabled(False)

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "frame": self.frame_combo.currentText(),
            "selector_type": self.selector_type_combo.currentText(),
            "selector": self.selector_combo.currentText().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.frame_combo.setCurrentText(data.get("frame", "Sub frame"))
        self.selector_type_combo.setCurrentText(data.get("selector_type", "CSS"))
        self.selector_combo.setCurrentText(str(data.get("selector", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))
        self._toggle_inputs()
