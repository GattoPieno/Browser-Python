from PyQt6.QtWidgets import (
    QApplication, QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QGroupBox, QRadioButton, QTextEdit, 
)
import sys


class ScrollDialog(QDialog):
    """Node: Scroll — cuộn trang theo hướng và độ lệch nhất định."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Scroll")
        self.resize(700, 430)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Delta X ---
        delta_x_layout = QHBoxLayout()
        self.delta_x_input = QLineEdit("0")
        self.delta_x_btn = QPushButton("{x}")
        self.delta_x_btn.setFixedWidth(40)
        delta_x_layout.addWidget(self.delta_x_input)
        delta_x_layout.addWidget(self.delta_x_btn)
        opt_layout.addRow("Delta X (horizontal scroll)", delta_x_layout)

        # --- Delta Y ---
        delta_y_layout = QHBoxLayout()
        self.delta_y_input = QLineEdit("0")
        self.delta_y_btn = QPushButton("{x}")
        self.delta_y_btn.setFixedWidth(40)
        delta_y_layout.addWidget(self.delta_y_input)
        delta_y_layout.addWidget(self.delta_y_btn)
        opt_layout.addRow("Delta Y (vertical scroll)", delta_y_layout)

        # --- Scroll Direction group ---
        direction_group = QGroupBox("Scroll Direction")
        dir_layout = QHBoxLayout()
        self.up_radio = QRadioButton("Up")
        self.down_radio = QRadioButton("Down")
        self.left_radio = QRadioButton("Left")
        self.right_radio = QRadioButton("Right")
        self.down_radio.setChecked(True)

        dir_layout.addWidget(self.up_radio)
        dir_layout.addWidget(self.down_radio)
        dir_layout.addWidget(self.left_radio)
        dir_layout.addWidget(self.right_radio)
        direction_group.setLayout(dir_layout)
        opt_layout.addRow(direction_group)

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
        """Lấy dữ liệu từ form"""
        if self.up_radio.isChecked():
            direction = "up"
        elif self.down_radio.isChecked():
            direction = "down"
        elif self.left_radio.isChecked():
            direction = "left"
        else:
            direction = "right"

        return {
            "delta_x": self.delta_x_input.text().strip(),
            "delta_y": self.delta_y_input.text().strip(),
            "direction": direction,
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        """Nạp dữ liệu vào form"""
        self.delta_x_input.setText(str(data.get("delta_x", "0")))
        self.delta_y_input.setText(str(data.get("delta_y", "0")))

        direction = data.get("direction", "down")
        if direction == "up":
            self.up_radio.setChecked(True)
        elif direction == "left":
            self.left_radio.setChecked(True)
        elif direction == "right":
            self.right_radio.setChecked(True)
        else:
            self.down_radio.setChecked(True)

        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        if data.get("result") == "fail":
            self.fail_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))


def open_scroll_config(parent=None, data=None):
    from gui.modal.scroll_dialog import ScrollDialog
    dialog = ScrollDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None


# ---------- Test Run ----------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    dlg = ScrollDialog()
    if dlg.exec():
        print("DATA:", dlg.get_data())
