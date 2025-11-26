from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTextEdit, QLabel, QComboBox, QRadioButton, QGroupBox
)
from PyQt6.QtCore import Qt

class ConditionDialog(QDialog):
    def __init__(self, parent=None, variables=None):
        super().__init__(parent)
        self.setWindowTitle("Condition")
        self.resize(400, 220)
        layout = QVBoxLayout(self)
        label = QLabel("Select left operand")
        layout.addWidget(label)
        self.left_combo = QComboBox()
        self.left_combo.addItem("")
        self.left_combo.insertSeparator(1)
        self.left_combo.addItem("Variables")
        if variables:
            self.left_combo.addItems(variables)
        layout.addWidget(self.left_combo)
        op_label = QLabel("Operator")
        layout.addWidget(op_label)
        self.op_combo = QComboBox()
        self.op_combo.addItems(["<", ">", "=", "!=", "<=", ">="])
        layout.addWidget(self.op_combo)
        btn_layout = QHBoxLayout()
        self.ok_btn = QPushButton("OK")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.ok_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)
        self.ok_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
    def get_condition(self):
        return {
            "left": self.left_combo.currentText(),
            "operator": self.op_combo.currentText()
        }

class CasePathDialog(QDialog):
    def _form_row(self, label_text, widget_or_layout):
        row = QHBoxLayout()
        label = QLabel(label_text)
        label.setMinimumWidth(220)
        row.addWidget(label)
        if isinstance(widget_or_layout, QHBoxLayout):
            row.addLayout(widget_or_layout)
        else:
            row.addWidget(widget_or_layout)
        return row
    """Node: Case Path — quản lý các nhánh điều kiện."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Case Path")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QVBoxLayout()
        # Input value row
        input_row = QHBoxLayout()
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("Enter value")
        self.var_btn = QPushButton("{x}")
        self.var_btn.setStyleSheet("background:#FBBF24;color:#fff;font-weight:bold;border:none;border-radius:4px;width:32px;")
        self.var_btn.setFixedWidth(32)
        input_row.addWidget(self.input_edit)
        input_row.addWidget(self.var_btn)
        opt_layout.addLayout(input_row)
        # Expression row
        expr_label_row = QHBoxLayout()
        expr_label = QLabel("Expression")
        guide_label = QLabel('<a href="#">Guide</a>')
        guide_label.setTextFormat(Qt.TextFormat.RichText)
        guide_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        guide_label.setOpenExternalLinks(True)
        expr_label_row.addWidget(expr_label)
        expr_label_row.addWidget(guide_label)
        expr_label_row.addStretch()
        opt_layout.addLayout(expr_label_row)
        self.expr_edit = QLineEdit()
        self.expr_edit.setPlaceholderText("Enter expression")
        opt_layout.addWidget(self.expr_edit)
        # Flags dropdown
        self.flags_combo = QComboBox()
        self.flags_combo.setEditable(True)
        self.flags_combo.setPlaceholderText("Flags")
        self.flags_combo.addItem("")
        self.flags_combo.addItem("Global (g)")
        self.flags_combo.addItem("Case insensitive (i)")
        self.flags_combo.addItem("Multiline (m)")
        opt_layout.addWidget(self.flags_combo)
        # Test button
        self.test_btn = QPushButton("Test")
        self.test_btn.setStyleSheet("background:#6366F1;color:#fff;font-weight:bold;border:none;border-radius:4px;padding:6px 18px;")
        opt_layout.addWidget(self.test_btn)
        # Output variable dropdown
        out_label = QLabel("Output variable")
        opt_layout.addWidget(out_label)
        self.output_combo = QComboBox()
        self.output_combo.setEditable(True)
        self.output_combo.setPlaceholderText("Please Select")
        self.output_combo.addItem("")
        self.output_combo.addItem("PROFILE_ID")
        self.output_combo.addItem("PROFILE_NAME")
        opt_layout.addWidget(self.output_combo)
        opt_tab.setLayout(opt_layout)

        # ========== TAB 2: SETTINGS ========== 
        set_tab = QWidget()
        set_layout = QVBoxLayout()

        # --- Sleep time ---
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_btn = QPushButton("")
        self.sleep_btn.setFixedWidth(32)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_btn)
        set_layout.addLayout(self._form_row("Sleep time (seconds) before run this node (0 to disable)", sleep_layout))

        # --- Timeout ---
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_btn = QPushButton("")
        self.timeout_btn.setFixedWidth(32)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_btn)
        set_layout.addLayout(self._form_row("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout))

        # --- Result after run ---
        result_group = QGroupBox("Result after run")
        result_layout = QHBoxLayout()
        self.result_success_radio = QRadioButton("Success node")
        self.result_fail_radio = QRadioButton("Fail node")
        self.result_success_radio.setChecked(True)
        result_layout.addWidget(self.result_success_radio)
        result_layout.addWidget(self.result_fail_radio)
        result_group.setLayout(result_layout)
        set_layout.addWidget(result_group)

        set_tab.setLayout(set_layout)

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
        self.var_btn.clicked.connect(self.show_variable_menu)
        self.test_btn.clicked.connect(self.test_case_path)
    def show_variable_menu(self):
        # Placeholder for variable selection modal
        pass
    def test_case_path(self):
        # Placeholder for test logic
        pass
    def get_data(self):
        return {
            "input_value": self.input_edit.text(),
            "expression": self.expr_edit.text(),
            "flags": self.flags_combo.currentText(),
            "output_variable": self.output_combo.currentText(),
            "note": self.note_edit.toPlainText(),
            "sleep_time": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success_radio.isChecked() else "fail",
        }
    def set_data(self, data):
        self.input_edit.setText(data.get("input_value", ""))
        self.expr_edit.setText(data.get("expression", ""))
        self.flags_combo.setCurrentText(data.get("flags", ""))
        self.output_combo.setCurrentText(data.get("output_variable", ""))
        self.note_edit.setText(data.get("note", ""))
        self.sleep_input.setText(data.get("sleep_time", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        result = data.get("result", "success")
        self.result_success_radio.setChecked(result == "success")
        self.result_fail_radio.setChecked(result == "fail")

def open_case_path_config(parent=None, data=None):
    dialog = CasePathDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
