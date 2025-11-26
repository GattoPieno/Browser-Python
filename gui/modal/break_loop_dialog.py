from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QTextEdit, QHBoxLayout, QTabWidget, QWidget, QFormLayout, QLineEdit, QGroupBox, QRadioButton, QCheckBox

class BreakLoopDialog(QDialog):
    """Dialog for Break Loop node"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Break Loop Node")
        self.resize(400, 320)
        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # === OPTIONS TAB ===
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        # Loop ID field
        loop_id_row = QHBoxLayout()
        self.loop_id_edit = QLineEdit()
        self.loop_id_edit.setPlaceholderText("")
        self.loop_id_edit.setMinimumHeight(32)
        self.loop_id_btn = QPushButton("{x}")
        self.loop_id_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.loop_id_btn.setFixedWidth(48)
        self.loop_id_btn.clicked.connect(self.show_loop_id_menu)
        loop_id_row.addWidget(self.loop_id_edit)
        loop_id_row.addWidget(self.loop_id_btn)
        loop_id_container = QWidget()
        loop_id_container.setLayout(loop_id_row)
        opt_layout.addRow(QLabel("Loop ID"), loop_id_container)
        # Stop loop checkbox
        self.stop_loop_checkbox = QCheckBox("Stop loop")
        opt_layout.addRow(self.stop_loop_checkbox)
        self.tabs.addTab(opt_tab, "Options")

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

        # === NOTE TAB ===
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Note (optional)")
        note_layout.addWidget(self.note_edit)
        self.tabs.addTab(note_tab, "Note")

        # Bottom buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        main_layout.addLayout(btn_layout)
        cancel_btn.clicked.connect(self.reject)
        save_btn.clicked.connect(self.accept)

    def show_loop_id_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.loop_id_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.loop_id_edit.setText("PROFILE_NAME"))
        menu.exec(self.loop_id_btn.mapToGlobal(self.loop_id_btn.rect().bottomLeft()))

    def set_data(self, data: dict):
        self.loop_id_edit.setText(data.get("loop_id", ""))
        self.stop_loop_checkbox.setChecked(data.get("stop_loop", False))
        self.note_edit.setPlainText(data.get("note", ""))
        self.sleep_input.setText(data.get("sleep", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        result = data.get("result", "success")
        self.result_success.setChecked(result == "success")
        self.result_fail.setChecked(result == "fail")

    def get_data(self):
        return {
            "loop_id": self.loop_id_edit.text(),
            "stop_loop": self.stop_loop_checkbox.isChecked(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }
