from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QGroupBox, QRadioButton, QTextEdit
)

class PressKeyDialog(QDialog):
    """Node: Press Key — nhấn phím trên bàn phím."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Press Key")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ========== 
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Key ---
        key_layout = QHBoxLayout()
        self.key_input = QLineEdit("")
        self.key_btn = QPushButton("{x}")
        self.key_btn.setFixedWidth(40)
        key_layout.addWidget(self.key_input)
        key_layout.addWidget(self.key_btn)
        opt_layout.addRow("Key (e.g. 'A', 'Enter', 'Ctrl')", key_layout)

        # --- Modifier group ---
        modifier_group = QGroupBox("Modifier")
        mod_layout = QHBoxLayout()
        self.ctrl_radio = QRadioButton("Ctrl")
        self.alt_radio = QRadioButton("Alt")
        self.shift_radio = QRadioButton("Shift")
        mod_layout.addWidget(self.ctrl_radio)
        mod_layout.addWidget(self.alt_radio)
        mod_layout.addWidget(self.shift_radio)
        modifier_group.setLayout(mod_layout)
        opt_layout.addRow(modifier_group)

        opt_tab.setLayout(opt_layout)

        # ========== TAB 2: SETTINGS ========== 
        set_tab = QWidget()
        set_layout = QFormLayout()

        # Sleep
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_var_btn = QPushButton("{x}")
        self.sleep_var_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_var_btn)
        set_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)

        # Timeout
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_var_btn = QPushButton("{x}")
        self.timeout_var_btn.setFixedWidth(40)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_var_btn)
        set_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)

        # Result after run
        result_group = QGroupBox("Result after run")
        result_layout = QHBoxLayout()
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        self.success_radio.setChecked(True)
        result_layout.addWidget(self.success_radio)
        result_layout.addWidget(self.fail_radio)
        result_group.setLayout(result_layout)
        set_layout.addRow(result_group)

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

    # ---------- Data Handling ----------
    def get_data(self):
        modifiers = []
        if self.ctrl_radio.isChecked():
            modifiers.append("Ctrl")
        if self.alt_radio.isChecked():
            modifiers.append("Alt")
        if self.shift_radio.isChecked():
            modifiers.append("Shift")
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "key": self.key_input.text().strip(),
            "modifiers": modifiers,
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.key_input.setText(str(data.get("key", "")))
        mods = data.get("modifiers", [])
        self.ctrl_radio.setChecked("Ctrl" in mods)
        self.alt_radio.setChecked("Alt" in mods)
        self.shift_radio.setChecked("Shift" in mods)
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        self.success_radio.setChecked(result == "success")
        self.fail_radio.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_press_key_config(parent=None, data=None):
    dialog = PressKeyDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
