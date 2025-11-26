from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QRadioButton, QButtonGroup, QGroupBox, QPushButton, QTextEdit, QLabel, QMenu
)
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt

class CloseTabDialog(QDialog):
    """Dialog cấu hình node 'Close Tab' với Options / Settings / Note"""
    def __init__(self, data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Close Tab Options")
        self.setMinimumWidth(500)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        main_layout = QVBoxLayout(self)
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)

        # ========== TAB 1: OPTIONS ==========
        options_tab = QWidget()
        options_layout = QVBoxLayout(options_tab)
        options_layout.setSpacing(15)

        self.type_group = QButtonGroup(self)
        self.radio_current = QRadioButton("Current tab")
        self.radio_select = QRadioButton("Select tab")
        self.type_group.addButton(self.radio_current)
        self.type_group.addButton(self.radio_select)
        self.radio_current.setChecked(True)

        radio_layout = QHBoxLayout()
        radio_layout.addWidget(self.radio_current)
        radio_layout.addWidget(self.radio_select)
        radio_layout.addStretch()
        options_layout.addLayout(radio_layout)

        # Tab number input (only visible if 'Select tab' is chosen)
        self.tab_number_label = QLabel("Tab number")
        self.tab_number_input = QLineEdit()
        self.tab_number_input.setPlaceholderText("0")
        self.tab_number_var_btn = self._create_var_button(self.tab_number_input)
        tab_number_layout = QHBoxLayout()
        tab_number_layout.addWidget(self.tab_number_input)
        tab_number_layout.addWidget(self.tab_number_var_btn)
        options_layout.addWidget(self.tab_number_label)
        options_layout.addLayout(tab_number_layout)
        self.tab_number_label.hide()
        self.tab_number_input.hide()
        self.tab_number_var_btn.hide()
        # Show/hide tab number input based on radio selection
        self.radio_select.toggled.connect(self._on_radio_toggled)
        self._on_radio_toggled()

        # ========== TAB 2: SETTINGS ==========
        settings_tab = QWidget()
        settings_layout = QFormLayout(settings_tab)
        settings_layout.setSpacing(16)
        self.sleep_input = QLineEdit("0")
        self.sleep_var_btn = self._create_var_button(self.sleep_input)
        sleep_layout = QHBoxLayout()
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_var_btn)
        settings_layout.addRow("Sleep time (seconds)", sleep_layout)
        self.timeout_input = QLineEdit("30")
        self.timeout_var_btn = self._create_var_button(self.timeout_input)
        timeout_layout = QHBoxLayout()
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_var_btn)
        settings_layout.addRow("Timeout (seconds)", timeout_layout)
        result_group = QGroupBox("Result")
        result_layout = QHBoxLayout()
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        result_layout.addWidget(self.success_radio)
        result_layout.addWidget(self.fail_radio)
        result_group.setLayout(result_layout)
        settings_layout.addRow(result_group)
        self.success_radio.setChecked(True)

        # ========== TAB 3: NOTE ==========
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)
        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText("Enter your notes for this action...")
        note_layout.addWidget(self.note_input)

        # Add tabs
        self.tab_widget.addTab(options_tab, "Options")
        self.tab_widget.addTab(settings_tab, "Settings")
        self.tab_widget.addTab(note_tab, "Note")

        # Save/Cancel buttons
        self.button_box = QPushButton("Save")
        self.cancel_box = QPushButton("Cancel")
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(self.button_box)
        btn_layout.addWidget(self.cancel_box)
        main_layout.addLayout(btn_layout)
        self.button_box.clicked.connect(self.accept)
        self.cancel_box.clicked.connect(self.reject)

        if data is not None:
            self.load_data(data)

    def _on_radio_toggled(self):
        if self.radio_select.isChecked():
            self.tab_number_label.show()
            self.tab_number_input.show()
            self.tab_number_var_btn.show()
        else:
            self.tab_number_label.hide()
            self.tab_number_input.hide()
            self.tab_number_var_btn.hide()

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

    def load_data(self, data):
        tab_mode = data.get("tabMode", "current")
        if tab_mode == "select":
            self.radio_select.setChecked(True)
            self.tab_number_input.setText(data.get("tabNumber", "0"))
        else:
            self.radio_current.setChecked(True)
        self.note_input.setPlainText(data.get("note", ""))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)

    def get_data(self):
        tab_mode = "select" if self.radio_select.isChecked() else "current"
        return {
            "tabMode": tab_mode,
            "tabNumber": self.tab_number_input.text() if tab_mode == "select" else None,
            "note": self.note_input.toPlainText(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.success_radio.isChecked() else "fail"
        }
