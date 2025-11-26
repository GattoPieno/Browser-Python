from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox, QLabel
)

class JavaScriptDialog(QDialog):
    """Node: JavaScript — thực thi JavaScript code tùy chỉnh."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JavaScript")
        self.resize(700, 500)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QVBoxLayout(opt_tab)
        opt_layout.setSpacing(15)

        # --- JavaScript Code ---
        code_label = QLabel("JavaScript Code")
        self.code_edit = QTextEdit()
        self.code_edit.setPlaceholderText("Enter JavaScript code to execute...\n\nExamples:\n• document.querySelector('button').click();\n• return document.title;\n• console.log('Script executed');\n• localStorage.setItem('key', 'value');")
        self.code_edit.setMinimumHeight(200)
        opt_layout.addWidget(code_label)
        opt_layout.addWidget(self.code_edit)

        # --- Execution options ---
        options_layout = QFormLayout()

        # Execution timing
        self.timing_combo = QComboBox()
        self.timing_combo.addItems(["Immediate", "Document ready", "Window load", "Delayed"])
        self.timing_combo.setCurrentText("Immediate")
        options_layout.addRow("Execution timing", self.timing_combo)

        # Delay time (for Delayed timing)
        delay_layout = QHBoxLayout()
        self.delay_input = QLineEdit("1000")
        self.delay_input.setPlaceholderText("Delay in milliseconds")
        self.delay_var_btn = QPushButton("{x}")
        self.delay_var_btn.setFixedWidth(40)
        delay_layout.addWidget(self.delay_input)
        delay_layout.addWidget(self.delay_var_btn)
        options_layout.addRow("Delay (ms)", delay_layout)

        # Return result
        self.return_result_check = QRadioButton("Return execution result")
        self.return_result_check.setChecked(True)
        options_layout.addRow("Result handling", self.return_result_check)

        # Variable to store result
        result_var_layout = QHBoxLayout()
        self.result_var_input = QLineEdit("")
        self.result_var_input.setPlaceholderText("Variable name to store result (optional)")
        self.result_var_btn = QPushButton("{x}")
        self.result_var_btn.setFixedWidth(40)
        result_var_layout.addWidget(self.result_var_input)
        result_var_layout.addWidget(self.result_var_btn)
        options_layout.addRow("Store result in", result_var_layout)

        opt_layout.addLayout(options_layout)

        # Behavior: toggle inputs based on timing
        self.timing_combo.currentTextChanged.connect(self._toggle_inputs)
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
        """Bật/tắt input tùy theo execution timing."""
        timing = self.timing_combo.currentText()

        # Enable/disable delay input based on timing
        is_delayed = timing == "Delayed"
        self.delay_input.setEnabled(is_delayed)
        self.delay_var_btn.setEnabled(is_delayed)

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "javascript_code": self.code_edit.toPlainText().strip(),
            "execution_timing": self.timing_combo.currentText(),
            "delay_ms": self.delay_input.text().strip(),
            "return_result": self.return_result_check.isChecked(),
            "result_variable": self.result_var_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.code_edit.setText(str(data.get("javascript_code", "")))
        self.timing_combo.setCurrentText(data.get("execution_timing", "Immediate"))
        self.delay_input.setText(str(data.get("delay_ms", "1000")))
        self.return_result_check.setChecked(data.get("return_result", True))
        self.result_var_input.setText(str(data.get("result_variable", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))
        self._toggle_inputs()