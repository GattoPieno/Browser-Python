from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QComboBox
)

class ClipboardDialog(QDialog):
    """Node: Clipboard — thao tác với clipboard."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Clipboard")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Action type ---
        self.action_combo = QComboBox()
        self.action_combo.addItems(["Copy to clipboard", "Paste from clipboard", "Clear clipboard", "Get clipboard content"])
        self.action_combo.setCurrentText("Copy to clipboard")
        opt_layout.addRow("Action", self.action_combo)

        # --- Text to copy (for copy action) ---
        text_layout = QHBoxLayout()
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Text to copy to clipboard")
        self.text_input.setMaximumHeight(80)
        self.text_var_btn = QPushButton("{x}")
        self.text_var_btn.setFixedWidth(40)
        text_layout.addWidget(self.text_input)
        text_layout.addWidget(self.text_var_btn)
        opt_layout.addRow("Text to copy", text_layout)

        # --- Selector (for paste action) ---
        selector_layout = QHBoxLayout()
        self.selector_input = QLineEdit("")
        self.selector_input.setPlaceholderText("CSS selector to paste into (for paste action)")
        self.selector_var_btn = QPushButton("{x}")
        self.selector_var_btn.setFixedWidth(40)
        selector_layout.addWidget(self.selector_input)
        selector_layout.addWidget(self.selector_var_btn)
        opt_layout.addRow("Target selector", selector_layout)

        # --- Variable to store result ---
        var_layout = QHBoxLayout()
        self.variable_input = QLineEdit("")
        self.variable_input.setPlaceholderText("Variable name to store clipboard content")
        self.var_var_btn = QPushButton("{x}")
        self.var_var_btn.setFixedWidth(40)
        var_layout.addWidget(self.variable_input)
        var_layout.addWidget(self.var_var_btn)
        opt_layout.addRow("Store result in variable", var_layout)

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

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "action": self.action_combo.currentText(),
            "text": self.text_input.toPlainText(),
            "selector": self.selector_input.text().strip(),
            "variable": self.variable_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.action_combo.setCurrentText(data.get("action", "Copy to clipboard"))
        self.text_input.setPlainText(str(data.get("text", "")))
        self.selector_input.setText(str(data.get("selector", "")))
        self.variable_input.setText(str(data.get("variable", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))