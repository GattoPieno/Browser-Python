from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout, QLineEdit, QPushButton, QLabel, QHBoxLayout, QTextEdit, QGroupBox, QRadioButton

class DisconnectDialog(QDialog):
    """Dialog for Disconnect node"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Disconnect Node")
        self.resize(520, 320)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ===== TAB OPTIONS =====
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        # Example option field
        self.reason_edit = QLineEdit()
        self.reason_edit.setPlaceholderText("Reason for disconnect...")
        self.reason_btn = QPushButton("{x}")
        self.reason_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.reason_btn.setFixedWidth(48)
        self.reason_btn.clicked.connect(self.show_reason_menu)
        reason_row = QHBoxLayout()
        reason_row.addWidget(self.reason_edit)
        reason_row.addWidget(self.reason_btn)
        reason_container = QWidget()
        reason_container.setLayout(reason_row)
        opt_layout.addRow(QLabel("Reason"), reason_container)
        self.tabs.addTab(opt_tab, "Options")

        # ===== TAB SETTINGS =====
        set_tab = QWidget()
        set_tab_layout = QVBoxLayout(set_tab)
        set_tab_layout.setContentsMargins(8, 8, 8, 8)
        set_tab_layout.setSpacing(12)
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
        layout.addLayout(btn_layout)
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    def show_reason_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.reason_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.reason_edit.setText("PROFILE_NAME"))
        menu.exec(self.reason_btn.mapToGlobal(self.reason_btn.rect().bottomLeft()))

    def set_data(self, data: dict):
        self.reason_edit.setText(data.get("reason", ""))
        self.sleep_input.setText(data.get("sleep", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        self.result_success.setChecked(data.get("result", "success") == "success")
        self.result_fail.setChecked(data.get("result", "success") == "fail")
        self.note_edit.setPlainText(data.get("note", ""))

    def get_data(self):
        return {
            "reason": self.reason_edit.text(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }
