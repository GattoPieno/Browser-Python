from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout, QLineEdit, QPushButton, QLabel, QHBoxLayout, QTextEdit, QComboBox, QCheckBox,QRadioButton, QGroupBox

class CmdDialog(QDialog):
    """Dialog for Cmd node"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Cmd Node")
        self.resize(600, 320)
        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        # === OPTIONS TAB ===
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        # Command field
        cmd_row = QHBoxLayout()
        self.cmd_edit = QTextEdit()
        self.cmd_edit.setPlaceholderText("For example: curl https://ifconfig.me/ip")
        self.cmd_btn = QPushButton("{x}")
        self.cmd_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.cmd_btn.setFixedWidth(48)
        self.cmd_btn.clicked.connect(self.show_cmd_menu)
        cmd_row.addWidget(self.cmd_edit)
        cmd_row.addWidget(self.cmd_btn)
        cmd_container = QWidget()
        cmd_container.setLayout(cmd_row)
        opt_layout.addRow(QLabel("Command"), cmd_container)
        # Wait for output
        self.wait_output_checkbox = QCheckBox("Wait for output")
        self.wait_output_checkbox.stateChanged.connect(self.toggle_output_fields)
        opt_layout.addRow(self.wait_output_checkbox)
        # Output pattern
        self.output_pattern_row = QHBoxLayout()
        self.output_pattern_edit = QLineEdit()
        self.output_pattern_edit.setPlaceholderText("")
        self.output_pattern_btn = QPushButton("{x}")
        self.output_pattern_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.output_pattern_btn.setFixedWidth(48)
        self.output_pattern_btn.clicked.connect(self.show_output_pattern_menu)
        self.output_pattern_row.addWidget(self.output_pattern_edit)
        self.output_pattern_row.addWidget(self.output_pattern_btn)
        self.output_pattern_container = QWidget()
        self.output_pattern_container.setLayout(self.output_pattern_row)
        opt_layout.addRow(QLabel("Output pattern (RegEx)"), self.output_pattern_container)
        # Output variable
        self.output_var_row = QHBoxLayout()
        self.output_var_combo = QComboBox()
        self.output_var_combo.setEditable(True)
        self.output_var_combo.addItems(["", "PROFILE_ID", "PROFILE_NAME"])
        self.output_var_btn = QPushButton("{x}")
        self.output_var_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.output_var_btn.setFixedWidth(48)
        self.output_var_btn.clicked.connect(self.show_output_var_menu)
        self.output_var_row.addWidget(self.output_var_combo)
        self.output_var_row.addWidget(self.output_var_btn)
        self.output_var_container = QWidget()
        self.output_var_container.setLayout(self.output_var_row)
        opt_layout.addRow(QLabel("Output variable (An array of all matched items)"), self.output_var_container)
        # Output stdout
        self.output_stdout_combo = QComboBox()
        self.output_stdout_combo.setEditable(True)
        self.output_stdout_combo.addItems(["", "PROFILE_ID", "PROFILE_NAME"])
        opt_layout.addRow(QLabel("Output stdout"), self.output_stdout_combo)
        # Output stderr
        self.output_stderr_combo = QComboBox()
        self.output_stderr_combo.setEditable(True)
        self.output_stderr_combo.addItems(["", "PROFILE_ID", "PROFILE_NAME"])
        opt_layout.addRow(QLabel("Output stderr"), self.output_stderr_combo)
        # Test button
        self.test_btn = QPushButton("Test")
        opt_layout.addRow(self.test_btn)
        self.tabs.addTab(opt_tab, "Options")
        # Hide output fields by default
        self.toggle_output_fields()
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
    def show_cmd_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.cmd_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.cmd_edit.setText("PROFILE_NAME"))
        menu.exec(self.cmd_btn.mapToGlobal(self.cmd_btn.rect().bottomLeft()))
    def show_output_pattern_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.output_pattern_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.output_pattern_edit.setText("PROFILE_NAME"))
        menu.exec(self.output_pattern_btn.mapToGlobal(self.output_pattern_btn.rect().bottomLeft()))
    def show_output_var_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.output_var_combo.setEditText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.output_var_combo.setEditText("PROFILE_NAME"))
        menu.exec(self.output_var_btn.mapToGlobal(self.output_var_btn.rect().bottomLeft()))
    def toggle_output_fields(self):
        checked = self.wait_output_checkbox.isChecked()
        self.output_pattern_container.setVisible(checked)
        self.output_var_container.setVisible(checked)
        self.output_stdout_combo.setVisible(checked)
        self.output_stderr_combo.setVisible(checked)
    def set_data(self, data: dict):
        self.cmd_edit.setText(data.get("command", ""))
        self.wait_output_checkbox.setChecked(data.get("wait_for_output", False))
        self.output_pattern_edit.setText(data.get("output_pattern", ""))
        self.output_var_combo.setEditText(data.get("output_variable", ""))
        self.output_stdout_combo.setEditText(data.get("output_stdout", ""))
        self.output_stderr_combo.setEditText(data.get("output_stderr", ""))
        self.note_edit.setPlainText(data.get("note", ""))
        self.toggle_output_fields()
    def get_data(self):
        return {
            "command": self.cmd_edit.toPlainText(),
            "wait_for_output": self.wait_output_checkbox.isChecked(),
            "output_pattern": self.output_pattern_edit.text(),
            "output_variable": self.output_var_combo.currentText(),
            "output_stdout": self.output_stdout_combo.currentText(),
            "output_stderr": self.output_stderr_combo.currentText(),
            "note": self.note_edit.toPlainText(),
        }
