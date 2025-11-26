from PyQt6.QtWidgets import (
    QApplication, QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QRadioButton, QGroupBox, QPushButton, QTextEdit, QLineEdit
)
import sys


class ClickDialog(QDialog):
    """Node: Click - giao diện theo hình mẫu (Options / Settings / Note)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Click Element")
        self.resize(700, 430)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Button group ---
        button_group = QGroupBox("Button")
        btn_layout = QHBoxLayout()
        self.left_radio = QRadioButton("Left")
        self.right_radio = QRadioButton("Right")
        self.center_radio = QRadioButton("Center")
        self.left_radio.setChecked(True)
        btn_layout.addWidget(self.left_radio)
        btn_layout.addWidget(self.right_radio)
        btn_layout.addWidget(self.center_radio)
        button_group.setLayout(btn_layout)
        opt_layout.addRow(button_group)

        # --- Select by group ---
        select_group = QGroupBox("Select by")
        select_layout = QHBoxLayout()
        self.selector_radio = QRadioButton("Selector")
        self.coords_radio = QRadioButton("Coordinates")
        self.selector_radio.setChecked(True)
        select_layout.addWidget(self.selector_radio)
        select_layout.addWidget(self.coords_radio)
        select_group.setLayout(select_layout)
        opt_layout.addRow(select_group)

        # --- Optional inputs (enabled later) ---
        self.selector_input = QLineEdit()
        self.selector_input.setPlaceholderText("CSS/XPath selector")
        self.coord_input = QLineEdit()
        self.coord_input.setPlaceholderText("x,y coordinates (e.g. 250,320)")
        opt_layout.addRow("Target", self.selector_input)
        opt_layout.addRow("Coordinates", self.coord_input)

        # Behavior: toggle inputs
        self.selector_radio.toggled.connect(self._toggle_inputs)
        self.coords_radio.toggled.connect(self._toggle_inputs)
        self._toggle_inputs()  # default state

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

        # Result radio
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

    # ---------- Logic ----------
    def _toggle_inputs(self):
        """Bật/tắt input tùy chọn theo chế độ."""
        if self.selector_radio.isChecked():
            self.selector_input.setEnabled(True)
            self.coord_input.setEnabled(False)
        else:
            self.selector_input.setEnabled(False)
            self.coord_input.setEnabled(True)

    # ---------- Data Handling ----------
    def get_data(self):
        """Trả toàn bộ dữ liệu cấu hình node"""
        if self.left_radio.isChecked():
            button = "left"
        elif self.right_radio.isChecked():
            button = "right"
        else:
            button = "center"

        mode = "selector" if self.selector_radio.isChecked() else "coordinates"
        target = self.selector_input.text() if mode == "selector" else self.coord_input.text()

        return {
            "button": button,
            "mode": mode,
            "target": target,
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        """Nạp dữ liệu vào form"""
        button = data.get("button", "left")
        if button == "right":
            self.right_radio.setChecked(True)
        elif button == "center":
            self.center_radio.setChecked(True)
        else:
            self.left_radio.setChecked(True)

        mode = data.get("mode", "selector")
        if mode == "coordinates":
            self.coords_radio.setChecked(True)
        else:
            self.selector_radio.setChecked(True)
        self._toggle_inputs()

        self.selector_input.setText(data.get("target", ""))
        self.coord_input.setText(data.get("target", ""))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        if data.get("result") == "fail":
            self.fail_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))


# Utility function to open ClickDialog and get/set node data

def open_click_config(parent, node):
    from gui.modal.click_dialog import ClickDialog
    dlg = ClickDialog(parent=parent)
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
    dlg = ClickDialog()
    if dlg.exec():
        print("DATA:", dlg.get_data())
