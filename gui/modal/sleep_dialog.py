from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout, QLineEdit, QPushButton, QLabel, QHBoxLayout, QRadioButton, QGroupBox, QTextEdit

class SleepDialog(QDialog):
    """Dialog for Sleep node with Fixed/Random time and variable insert"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sleep Node")
        self.resize(500, 220)
        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # === OPTIONS TAB ===
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        self.fixed_radio = QRadioButton("Fixed time")
        self.random_radio = QRadioButton("Random")
        self.fixed_radio.setChecked(True)
        radio_row = QHBoxLayout()
        radio_row.addWidget(self.fixed_radio)
        radio_row.addWidget(self.random_radio)
        radio_container = QWidget()
        radio_container.setLayout(radio_row)
        opt_layout.addRow(radio_container)
        # Fixed time field
        self.seconds_row = QHBoxLayout()
        self.seconds_edit = QLineEdit()
        self.seconds_edit.setMinimumHeight(32)
        self.seconds_btn = QPushButton("{x}")
        self.seconds_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.seconds_btn.setFixedWidth(48)
        self.seconds_btn.clicked.connect(self.show_seconds_menu)
        self.seconds_row.addWidget(self.seconds_edit)
        self.seconds_row.addWidget(self.seconds_btn)
        self.seconds_container = QWidget()
        self.seconds_container.setLayout(self.seconds_row)
        opt_layout.addRow(QLabel("Seconds"), self.seconds_container)
        # Random time fields
        self.from_row = QHBoxLayout()
        self.from_edit = QLineEdit()
        self.from_edit.setMinimumHeight(32)
        self.from_btn = QPushButton("{x}")
        self.from_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.from_btn.setFixedWidth(48)
        self.from_btn.clicked.connect(self.show_from_menu)
        self.from_row.addWidget(self.from_edit)
        self.from_row.addWidget(self.from_btn)
        self.from_container = QWidget()
        self.from_container.setLayout(self.from_row)
        self.to_row = QHBoxLayout()
        self.to_edit = QLineEdit()
        self.to_edit.setMinimumHeight(32)
        self.to_btn = QPushButton("{x}")
        self.to_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.to_btn.setFixedWidth(48)
        self.to_btn.clicked.connect(self.show_to_menu)
        self.to_row.addWidget(self.to_edit)
        self.to_row.addWidget(self.to_btn)
        self.to_container = QWidget()
        self.to_container.setLayout(self.to_row)
        # Add random fields but hide by default
        opt_layout.addRow(QLabel("From (seconds)"), self.from_container)
        opt_layout.addRow(QLabel("To (seconds)"), self.to_container)
        self.from_container.hide()
        self.to_container.hide()
        self.tabs.addTab(opt_tab, "Options")
        # Radio logic
        self.fixed_radio.toggled.connect(self.toggle_mode)
        self.random_radio.toggled.connect(self.toggle_mode)
        # === SETTINGS TAB ===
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

        self.tabs.addTab(set_tab, "Settings")
        # ===== TAB NOTE =====
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Write note for this node...")
        note_layout.addWidget(self.note_edit)
        self.tabs.addTab(note_tab, "Note")

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        main_layout.addLayout(btn_layout)

        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    def show_seconds_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.seconds_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.seconds_edit.setText("PROFILE_NAME"))
        menu.exec(self.seconds_btn.mapToGlobal(self.seconds_btn.rect().bottomLeft()))

    def show_from_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.from_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.from_edit.setText("PROFILE_NAME"))
        menu.exec(self.from_btn.mapToGlobal(self.from_btn.rect().bottomLeft()))

    def show_to_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.to_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.to_edit.setText("PROFILE_NAME"))
        menu.exec(self.to_btn.mapToGlobal(self.to_btn.rect().bottomLeft()))

    def toggle_mode(self):
        if self.fixed_radio.isChecked():
            self.seconds_container.show()
            self.from_container.hide()
            self.to_container.hide()
        else:
            self.seconds_container.hide()
            self.from_container.show()
            self.to_container.show()

    def set_data(self, data: dict):
        mode = data.get("mode", "fixed")
        self.fixed_radio.setChecked(mode == "fixed")
        self.random_radio.setChecked(mode == "random")
        self.seconds_edit.setText(data.get("seconds", "1"))
        self.from_edit.setText(data.get("from_seconds", "1"))
        self.to_edit.setText(data.get("to_seconds", "3"))
        self.note_edit.setText(data.get("note", ""))
        self.toggle_mode()

    def get_data(self):
        if self.fixed_radio.isChecked():
            return {
                "mode": "fixed",
                "seconds": self.seconds_edit.text(),
                "note": self.note_edit.toPlainText(),
            }
        else:
            return {
                "mode": "random",
                "from_seconds": self.from_edit.text(),
                "to_seconds": self.to_edit.text(),
                "note": self.note_edit.toPlainText(),
            }