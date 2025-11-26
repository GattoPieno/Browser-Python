from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QPushButton, QLabel, QHBoxLayout, QTextEdit, QTabWidget, QWidget, QGroupBox

class ProfileNoteDialog(QDialog):
    """Dialog for Profile Note node"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Profile Note Node")
        self.resize(520, 320)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ===== TAB NOTE =====
        note_tab = QWidget()
        note_layout = QFormLayout(note_tab)
        note_row = QHBoxLayout()
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Profile note...")
        self.note_btn = QPushButton("{x}")
        self.note_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.note_btn.setFixedWidth(48)
        self.note_btn.clicked.connect(self.show_note_menu)
        note_row.addWidget(self.note_edit)
        note_row.addWidget(self.note_btn)
        note_container = QWidget()
        note_container.setLayout(note_row)
        note_layout.addRow(QLabel("Note"), note_container)
        self.tabs.addTab(note_tab, "Options")

        # ===== TAB SETTINGS =====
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
        from PyQt6.QtWidgets import QLineEdit, QRadioButton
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

        # ===== TAB NODE NOTE =====
        node_note_tab = QWidget()
        node_note_layout = QVBoxLayout(node_note_tab)
        self.node_note_edit = QTextEdit()
        self.node_note_edit.setPlaceholderText("Write note for this node...")
        node_note_layout.addWidget(self.node_note_edit)
        self.tabs.addTab(node_note_tab, "Note")

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    def show_note_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.note_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.note_edit.setText("PROFILE_NAME"))
        menu.exec(self.note_btn.mapToGlobal(self.note_btn.rect().bottomLeft()))

    def set_data(self, data: dict):
        self.note_edit.setText(data.get("note", ""))
        self.sleep_input.setText(data.get("sleep", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        result = data.get("result", "success")
        self.result_success.setChecked(result == "success")
        self.result_fail.setChecked(result == "fail")
        self.node_note_edit.setPlainText(data.get("node_note", ""))

    def get_data(self):
        return {
            "note": self.note_edit.toPlainText(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success.isChecked() else "fail",
            "node_note": self.node_note_edit.toPlainText(),
        }