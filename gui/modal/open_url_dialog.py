from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QRadioButton, QGroupBox, QPushButton, QTextEdit, QLabel, QMenu
)
from PyQt6.QtGui import QAction

class OpenUrlDialog(QDialog):
    """Cửa sổ cấu hình node 'Open URL' — gồm Options / Settings / Note"""
    def __init__(self, data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Open URL")
        self.resize(680, 420)
        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        # ========== TAB 1: OPTIONS ==========
        options_tab = QWidget()
        options_layout = QVBoxLayout(options_tab)
        options_layout.setSpacing(15)
        url_label = QLabel("Url")
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https:")
        self.url_input.setClearButtonEnabled(True)
        self.url_var_btn = self._create_var_button(self.url_input)
        url_input_layout = QHBoxLayout()
        url_input_layout.addWidget(self.url_input)
        url_input_layout.addWidget(self.url_var_btn)
        options_layout.addWidget(url_label)
        options_layout.addLayout(url_input_layout)
        wait_label = QLabel("Wait time (milliseconds) - Default is wait until page loaded")
        self.wait_input = QLineEdit("0")
        self.wait_input.setPlaceholderText("0")
        self.wait_input.setClearButtonEnabled(True)
        self.wait_var_btn = self._create_var_button(self.wait_input)
        wait_input_layout = QHBoxLayout()
        wait_input_layout.addWidget(self.wait_input)
        wait_input_layout.addWidget(self.wait_var_btn)
        options_layout.addWidget(wait_label)
        options_layout.addLayout(wait_input_layout)
        nav_label = QLabel("Wait for navigation")
        nav_layout = QHBoxLayout()
        self.load_radio = QRadioButton("Load")
        self.dom_radio = QRadioButton("DOMContentLoaded")
        self.networkidle_radio = QRadioButton("Networkidle")
        self.commit_radio = QRadioButton("Commit")
        self.networkidle_radio.setChecked(True)
        for rb in [self.load_radio, self.dom_radio, self.networkidle_radio, self.commit_radio]:
            nav_layout.addWidget(rb)
        options_layout.addWidget(nav_label)
        options_layout.addLayout(nav_layout)
        # ========== TAB 2: SETTINGS ==========
        settings_tab = QWidget()
        settings_layout = QFormLayout(settings_tab)
        settings_layout.setSpacing(16)
        self.sleep_input = QLineEdit("0")
        self.sleep_var_btn = self._create_var_button(self.sleep_input)
        sleep_layout = QHBoxLayout()
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_var_btn)
        settings_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)
        self.timeout_input = QLineEdit("30")
        self.timeout_var_btn = self._create_var_button(self.timeout_input)
        timeout_layout = QHBoxLayout()
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_var_btn)
        settings_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)
        result_group = QGroupBox("Result after run")
        result_layout = QHBoxLayout()
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        self.success_radio.setChecked(True)
        result_layout.addWidget(self.success_radio)
        result_layout.addWidget(self.fail_radio)
        result_group.setLayout(result_layout)
        settings_layout.addRow(result_group)
        # ========== TAB 3: NOTE ========== 
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Write note for this node...")
        note_layout.addWidget(self.note_edit)
        self.tabs.addTab(options_tab, "Options")
        self.tabs.addTab(settings_tab, "Settings")
        self.tabs.addTab(note_tab, "Note")
        self.cancel_btn = QPushButton("Cancel")
        self.save_btn = QPushButton("Save")
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        main_layout.addLayout(btn_layout)
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)
        if data is not None:
            self.set_data(data)
    def _create_var_button(self, target_lineedit):
        button = QPushButton("X \u25BC")
        button.setFixedSize(30, 30)
        button.setStyleSheet("""
            QPushButton {
                background-color: #e67e22;
                color: white;
                border: 1px solid #e67e22;
                border-radius: 4px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #d35400;
            }
        """)
        menu = QMenu(button)
        menu.setStyleSheet("""
            QMenu {
                background: white;
                border: 1px solid #e67e22;
            }
            QMenu::item {
                padding: 6px 24px 6px 24px;
            }
            QMenu::item:selected {
                background: #f5cba7;
            }
        """)
        menu.addSection("Variables")
        for var in ["PROFILE_ID", "PROFILE_NAME"]:
            action = QAction(var, button)
            action.triggered.connect(lambda checked, v=var: target_lineedit.insert(v))
            menu.addAction(action)
        button.clicked.connect(lambda: menu.exec(button.mapToGlobal(button.rect().bottomLeft())))
        return button
    def get_data(self) -> dict:
        return {
            "url": self.url_input.text().strip(),
            "wait_time": self.wait_input.text().strip(),
            "wait_for": self._get_wait_for(),
            "sleep": self.sleep_input.text().strip(),
            "timeout": self.timeout_input.text().strip(),
            "result": "success" if self.success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText().strip(),
        }
    def set_data(self, data: dict):
        self.url_input.setText(data.get("url", ""))
        self.wait_input.setText(str(data.get("wait_time", "0")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        if data.get("result") == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        wait_for = data.get("wait_for", "networkidle").lower()
        mapping = {
            "load": self.load_radio,
            "domcontentloaded": self.dom_radio,
            "networkidle": self.networkidle_radio,
            "commit": self.commit_radio,
        }
        if wait_for in mapping:
            mapping[wait_for].setChecked(True)
        self.note_edit.setText(data.get("note", ""))
    def _get_wait_for(self):
        if self.load_radio.isChecked():
            return "load"
        elif self.dom_radio.isChecked():
            return "domcontentloaded"
        elif self.networkidle_radio.isChecked():
            return "networkidle"
        elif self.commit_radio.isChecked():
            return "commit"
        return "networkidle"
