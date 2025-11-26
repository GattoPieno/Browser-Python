from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit
)

class SetVariableDialog(QDialog):
    """Node: Set Variable — gán giá trị cho biến."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Set Variable")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        from PyQt6.QtWidgets import QComboBox, QGroupBox, QRadioButton
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Select variable (QComboBox) ---
        var_layout = QHBoxLayout()
        self.var_combo = QComboBox()
        self.var_combo.setEditable(True)
        self.var_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.var_combo.setMinimumWidth(300)
        self.var_combo.addItem("")
        self.var_combo.addItem("PROFILE_ID")
        self.var_combo.addItem("PROFILE_NAME")
        var_layout.addWidget(self.var_combo)
        opt_layout.addRow("Select variable", var_layout)

        # --- Operator (QComboBox) ---
        op_layout = QHBoxLayout()
        self.op_combo = QComboBox()
        self.op_combo.setMinimumWidth(300)
        self.op_combo.addItems(["=", "+", "-", "*", "/", "Concatenate"])
        op_layout.addWidget(self.op_combo)
        opt_layout.addRow("Operator", op_layout)

        # --- Variable or value ---
        value_layout = QHBoxLayout()
        self.value_input = QLineEdit("")
        self.value_btn = QPushButton("{x}")
        self.value_btn.setFixedWidth(40)
        value_layout.addWidget(self.value_input)
        value_layout.addWidget(self.value_btn)
        opt_layout.addRow("Variable or value", value_layout)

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

        # Sleep time
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_input.setMinimumHeight(32)
        self.sleep_btn = QPushButton("{x}")
        self.sleep_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_btn)
        settings_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)

        # Timeout
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_input.setMinimumHeight(32)
        self.timeout_btn = QPushButton("{x}")
        self.timeout_btn.setFixedWidth(40)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_btn)
        settings_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)

        set_tab_layout.addWidget(settings_group)

        # Result after run group
        result_group = QGroupBox("Result after run")
        result_group.setStyleSheet("QGroupBox { border: 1px solid #d3d3d3; border-radius: 8px; margin-top: 8px; background: #fff; } ")
        result_layout = QHBoxLayout(result_group)
        self.result_success = QRadioButton("Success node")
        self.result_fail = QRadioButton("Fail node")
        self.result_success.setChecked(True)
        result_layout.addWidget(self.result_success)
        result_layout.addWidget(self.result_fail)
        set_tab_layout.addWidget(result_group)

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
        return {
            "var_name": self.var_combo.currentText().strip(),
            "operator": self.op_combo.currentText().strip(),
            "value": self.value_input.text().strip(),
            "sleep": self.sleep_input.text().strip(),
            "timeout": self.timeout_input.text().strip(),
            "result": "success" if self.result_success.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        var_name = str(data.get("var_name", ""))
        idx = self.var_combo.findText(var_name)
        if idx >= 0:
            self.var_combo.setCurrentIndex(idx)
        else:
            self.var_combo.setEditText(var_name)
        operator = str(data.get("operator", "="))
        idx_op = self.op_combo.findText(operator)
        if idx_op >= 0:
            self.op_combo.setCurrentIndex(idx_op)
        else:
            self.op_combo.setEditText(operator)
        self.value_input.setText(str(data.get("value", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = str(data.get("result", "success"))
        self.result_success.setChecked(result == "success")
        self.result_fail.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_set_variable_config(parent=None, data=None):
    dialog = SetVariableDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
