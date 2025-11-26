from PyQt6.QtWidgets import (
    QApplication, QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QRadioButton, QGroupBox, QPushButton, QTextEdit, QLineEdit
)
import sys


class GoForwardDialog(QDialog):
    """Node: Go Forward"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Go Forward")
        self.resize(680, 420)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ---------- TAB 1: Options ----------
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # Steps field
        steps_layout = QHBoxLayout()
        self.steps_input = QLineEdit("1")
        self.steps_input.setPlaceholderText("Number of steps to go forward (default 1)")
        self.steps_btn = QPushButton("{x}")
        self.steps_btn.setFixedWidth(40)
        steps_layout.addWidget(self.steps_input)
        steps_layout.addWidget(self.steps_btn)
        opt_layout.addRow("Steps", steps_layout)

        # Wait for navigation options
        wait_group = QGroupBox("Wait for navigation after forward")
        wait_layout = QHBoxLayout()
        self.load_radio = QRadioButton("Load")
        self.dom_radio = QRadioButton("DOMContentloaded")
        self.netidle0_radio = QRadioButton("Networkidle0")
        self.netidle2_radio = QRadioButton("Networkidle2")
        self.netidle2_radio.setChecked(True)
        for rb in [self.load_radio, self.dom_radio, self.netidle0_radio, self.netidle2_radio]:
            wait_layout.addWidget(rb)
        wait_group.setLayout(wait_layout)
        opt_layout.addRow(wait_group)

        opt_tab.setLayout(opt_layout)

        # ---------- TAB 2: Settings ----------
        set_tab = QWidget()
        set_layout = QFormLayout()

        self.sleep_input = QLineEdit("0")
        self.timeout_input = QLineEdit("30")
        set_layout.addRow("Sleep time (s)", self.sleep_input)
        set_layout.addRow("Timeout (s)", self.timeout_input)

        result_group = QGroupBox("Result after run")
        res_layout = QHBoxLayout()
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        self.success_radio.setChecked(True)
        res_layout.addWidget(self.success_radio)
        res_layout.addWidget(self.fail_radio)
        result_group.setLayout(res_layout)
        set_layout.addRow(result_group)
        set_tab.setLayout(set_layout)

        # ---------- TAB 3: Note ----------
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

    # ---------- Data methods ----------
    def get_data(self):
        return {
            "steps": self.steps_input.text().strip(),
            "wait_for": self._get_wait_for(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.steps_input.setText(str(data.get("steps", "1")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        if data.get("result") == "fail":
            self.fail_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))

    def _get_wait_for(self):
        if self.load_radio.isChecked():
            return "load"
        elif self.dom_radio.isChecked():
            return "domcontentloaded"
        elif self.netidle0_radio.isChecked():
            return "networkidle0"
        return "networkidle2"


# Utility function to open GoForwardDialog and get/set node data

def open_go_forward_config(parent, node):
    from gui.modal.go_forward_dialog import GoForwardDialog
    dlg = GoForwardDialog(parent=parent)
    if hasattr(node, 'params'):
        dlg.set_data(node.params)
    if dlg.exec():
        new_data = dlg.get_data()
        node.set_params(new_data)
        return new_data
    return None


# ---------- Test run ----------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    dlg = GoForwardDialog()
    if dlg.exec():
        print("DATA:", dlg.get_data())
