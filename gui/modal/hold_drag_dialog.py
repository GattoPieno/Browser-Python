from PyQt6.QtWidgets import (
    QApplication, QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QRadioButton, QGroupBox, QPushButton, QTextEdit, QLineEdit
)
import sys


class HoldDragDialog(QDialog):
    """Node: Hold & Drag — kéo chuột từ vị trí này sang vị trí khác"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hold & Drag")
        self.resize(700, 450)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- From X ---
        from_x_layout = QHBoxLayout()
        self.from_x_input = QLineEdit()
        self.from_x_input.setPlaceholderText("")
        self.from_x_btn = QPushButton("{x}")
        self.from_x_btn.setFixedWidth(40)
        from_x_layout.addWidget(self.from_x_input)
        from_x_layout.addWidget(self.from_x_btn)
        opt_layout.addRow("From X coordinate", from_x_layout)

        # --- From Y ---
        from_y_layout = QHBoxLayout()
        self.from_y_input = QLineEdit()
        self.from_y_input.setPlaceholderText("")
        self.from_y_btn = QPushButton("{x}")
        self.from_y_btn.setFixedWidth(40)
        from_y_layout.addWidget(self.from_y_input)
        from_y_layout.addWidget(self.from_y_btn)
        opt_layout.addRow("From Y coordinate", from_y_layout)

        # --- To X ---
        to_x_layout = QHBoxLayout()
        self.to_x_input = QLineEdit()
        self.to_x_input.setPlaceholderText("")
        self.to_x_btn = QPushButton("{x}")
        self.to_x_btn.setFixedWidth(40)
        to_x_layout.addWidget(self.to_x_input)
        to_x_layout.addWidget(self.to_x_btn)
        opt_layout.addRow("To X coordinate", to_x_layout)

        # --- To Y ---
        to_y_layout = QHBoxLayout()
        self.to_y_input = QLineEdit()
        self.to_y_input.setPlaceholderText("")
        self.to_y_btn = QPushButton("{x}")
        self.to_y_btn.setFixedWidth(40)
        to_y_layout.addWidget(self.to_y_input)
        to_y_layout.addWidget(self.to_y_btn)
        opt_layout.addRow("To Y coordinate", to_y_layout)

        # --- Hold timeout ---
        hold_layout = QHBoxLayout()
        self.hold_input = QLineEdit("1000")
        self.hold_btn = QPushButton("{x}")
        self.hold_btn.setFixedWidth(40)
        hold_layout.addWidget(self.hold_input)
        hold_layout.addWidget(self.hold_btn)
        opt_layout.addRow("Hold timeout (milliseconds)", hold_layout)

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

        # Result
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
        """Lấy toàn bộ dữ liệu"""
        return {
            "from_x": self.from_x_input.text().strip(),
            "from_y": self.from_y_input.text().strip(),
            "to_x": self.to_x_input.text().strip(),
            "to_y": self.to_y_input.text().strip(),
            "hold_timeout": self.hold_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        """Nạp dữ liệu vào form"""
        self.from_x_input.setText(str(data.get("from_x", "")))
        self.from_y_input.setText(str(data.get("from_y", "")))
        self.to_x_input.setText(str(data.get("to_x", "")))
        self.to_y_input.setText(str(data.get("to_y", "")))
        self.hold_input.setText(str(data.get("hold_timeout", "1000")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        if data.get("result") == "fail":
            self.fail_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))


# Utility function to open HoldDragDialog and get/set node data

def open_hold_drag_config(parent, node):
    from gui.modal.hold_drag_dialog import HoldDragDialog
    dlg = HoldDragDialog(parent=parent)
    if hasattr(node, 'params'):
        dlg.set_data(node.params)
    if dlg.exec():
        new_data = dlg.get_data()
        node.set_params(new_data)
        return new_data
    return None


# ---------- Test Run ----------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    dlg = HoldDragDialog()
    if dlg.exec():
        print("DATA:", dlg.get_data())
