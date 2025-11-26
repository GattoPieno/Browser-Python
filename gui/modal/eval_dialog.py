from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox, QLabel
)

class EvalDialog(QDialog):
    """Node: Eval — thực thi JavaScript code trong browser context."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Eval")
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
        self.code_edit.setPlaceholderText("Enter JavaScript code to execute...\n\nExample:\nreturn document.title;\n\nor\n\nconsole.log('Hello from eval');\nreturn 'done';")
        self.code_edit.setMinimumHeight(150)
        opt_layout.addWidget(code_label)
        opt_layout.addWidget(self.code_edit)

        # --- Execution context ---
        context_layout = QFormLayout()
        self.context_combo = QComboBox()
        self.context_combo.addItems(["Page context", "Frame context", "Extension context"])
        self.context_combo.setCurrentText("Page context")
        context_layout.addRow("Execution context", self.context_combo)

        # --- Frame selector (for Frame context) ---
        frame_layout = QHBoxLayout()
        self.frame_input = QLineEdit("")
        self.frame_input.setPlaceholderText("Frame selector (CSS/XPath) or index")
        self.frame_var_btn = QPushButton("{x}")
        self.frame_var_btn.setFixedWidth(40)
        frame_layout.addWidget(self.frame_input)
        frame_layout.addWidget(self.frame_var_btn)
        context_layout.addRow("Frame selector", frame_layout)

        opt_layout.addLayout(context_layout)

        # --- Variable to store result ---
        result_var_layout = QHBoxLayout()
        self.result_var_input = QLineEdit("")
        self.result_var_input.setPlaceholderText("Variable name to store result (optional)")
        self.result_var_btn = QPushButton("{x}")
        self.result_var_btn.setFixedWidth(40)
        result_var_layout.addWidget(self.result_var_input)
        result_var_layout.addWidget(self.result_var_btn)
        opt_layout.addLayout(result_var_layout)

        # Behavior: toggle inputs based on context
        self.context_combo.currentTextChanged.connect(self._toggle_inputs)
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
        """Bật/tắt input tùy theo execution context."""
        context = self.context_combo.currentText()

        # Enable/disable frame selector based on context
        is_frame_context = context == "Frame context"
        self.frame_input.setEnabled(is_frame_context)
        self.frame_var_btn.setEnabled(is_frame_context)

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "javascript_code": self.code_edit.toPlainText().strip(),
            "execution_context": self.context_combo.currentText(),
            "frame_selector": self.frame_input.text().strip(),
            "result_variable": self.result_var_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.code_edit.setText(str(data.get("javascript_code", "")))
        self.context_combo.setCurrentText(data.get("execution_context", "Page context"))
        self.frame_input.setText(str(data.get("frame_selector", "")))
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