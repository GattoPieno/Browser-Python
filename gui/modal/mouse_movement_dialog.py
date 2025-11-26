from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QGroupBox, QRadioButton, QTextEdit
)

class MouseMovementDialog(QDialog):
    """Node: Mouse Movement — di chuyển chuột đến vị trí hoặc theo đường đi."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mouse Movement")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Target X ---
        target_x_layout = QHBoxLayout()
        self.target_x_input = QLineEdit("0")
        self.target_x_btn = QPushButton("{x}")
        self.target_x_btn.setFixedWidth(40)
        target_x_layout.addWidget(self.target_x_input)
        target_x_layout.addWidget(self.target_x_btn)
        opt_layout.addRow("Target X (horizontal)", target_x_layout)

        # --- Target Y ---
        target_y_layout = QHBoxLayout()
        self.target_y_input = QLineEdit("0")
        self.target_y_btn = QPushButton("{x}")
        self.target_y_btn.setFixedWidth(40)
        target_y_layout.addWidget(self.target_y_input)
        target_y_layout.addWidget(self.target_y_btn)
        opt_layout.addRow("Target Y (vertical)", target_y_layout)

        # --- Movement Type group ---
        movement_group = QGroupBox("Movement Type")
        move_layout = QHBoxLayout()
        self.direct_radio = QRadioButton("Direct")
        self.path_radio = QRadioButton("Path")
        self.direct_radio.setChecked(True)
        move_layout.addWidget(self.direct_radio)
        move_layout.addWidget(self.path_radio)
        movement_group.setLayout(move_layout)
        opt_layout.addRow(movement_group)

        opt_tab.setLayout(opt_layout)

        # ========== TAB 2: SETTINGS ==========
        set_tab = QWidget()
        set_layout = QFormLayout()

        # Speed
        speed_layout = QHBoxLayout()
        self.speed_input = QLineEdit("1.0")
        self.speed_var_btn = QPushButton("{x}")
        self.speed_var_btn.setFixedWidth(40)
        speed_layout.addWidget(self.speed_input)
        speed_layout.addWidget(self.speed_var_btn)
        set_layout.addRow("Speed (pixels/ms)", speed_layout)

        # Sleep
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_var_btn = QPushButton("{x}")
        self.sleep_var_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_var_btn)
        set_layout.addRow("Sleep time before run (0 to disable)", sleep_layout)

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
        movement_type = "direct" if self.direct_radio.isChecked() else "path"
        return {
            "target_x": self.target_x_input.text().strip(),
            "target_y": self.target_y_input.text().strip(),
            "movement_type": movement_type,
            "speed": self.speed_input.text(),
            "sleep": self.sleep_input.text(),
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.target_x_input.setText(str(data.get("target_x", "0")))
        self.target_y_input.setText(str(data.get("target_y", "0")))
        if data.get("movement_type", "direct") == "path":
            self.path_radio.setChecked(True)
        else:
            self.direct_radio.setChecked(True)
        self.speed_input.setText(str(data.get("speed", "1.0")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.note_edit.setText(data.get("note", ""))


def open_mouse_movement_config(parent=None, data=None):
    dialog = MouseMovementDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
