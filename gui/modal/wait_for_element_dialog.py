from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout, QLineEdit, QPushButton, QLabel, QHBoxLayout, QTextEdit, QGroupBox, QRadioButton

class WaitForElementDialog(QDialog):
    """Dialog for Wait For Element node"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wait For Element Node")
        self.resize(500, 220)
        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        # === OPTIONS TAB ===
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        # Selector field
        selector_row = QHBoxLayout()
        self.selector_edit = QLineEdit()
        self.selector_edit.setPlaceholderText("Selector (CSS/XPath)")
        self.selector_edit.setMinimumHeight(32)
        self.selector_btn = QPushButton("{x}")
        self.selector_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.selector_btn.setFixedWidth(48)
        self.selector_btn.clicked.connect(self.show_selector_menu)
        selector_row.addWidget(self.selector_edit)
        selector_row.addWidget(self.selector_btn)
        selector_container = QWidget()
        selector_container.setLayout(selector_row)
        opt_layout.addRow(QLabel("Selector"), selector_container)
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

    def show_selector_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.selector_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.selector_edit.setText("PROFILE_NAME"))
        menu.exec(self.selector_btn.mapToGlobal(self.selector_btn.rect().bottomLeft()))

    def set_data(self, data: dict):
        self.selector_edit.setText(data.get("selector", ""))
        self.timeout_input.setText(data.get("timeout", "30"))
        self.note_edit.setPlainText(data.get("note", ""))

    def get_data(self):
        return {
            "selector": self.selector_edit.text(),
            "timeout": self.timeout_input.text(),
            "note": self.note_edit.toPlainText(),
        }
