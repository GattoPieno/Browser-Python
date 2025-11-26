from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QGroupBox, QRadioButton, QTextEdit
)

class SelectDropdownDialog(QDialog):
    """Node: Select Dropdown — chọn giá trị trong dropdown trên trang."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Dropdown")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Selector ---
        selector_layout = QHBoxLayout()
        self.selector_input = QLineEdit("")
        self.selector_btn = QPushButton("{x}")
        self.selector_btn.setFixedWidth(40)
        selector_layout.addWidget(self.selector_input)
        selector_layout.addWidget(self.selector_btn)
        opt_layout.addRow("CSS/XPath Selector", selector_layout)

        # --- Search Type group ---
        search_group = QGroupBox("Search Type")
        search_layout = QHBoxLayout()
        self.css_radio = QRadioButton("CSS")
        self.xpath_radio = QRadioButton("XPath")
        self.css_radio.setChecked(True)
        search_layout.addWidget(self.css_radio)
        search_layout.addWidget(self.xpath_radio)
        search_group.setLayout(search_layout)
        opt_layout.addRow(search_group)

        # --- Value ---
        value_layout = QHBoxLayout()
        self.value_input = QLineEdit("")
        self.value_btn = QPushButton("{x}")
        self.value_btn.setFixedWidth(40)
        value_layout.addWidget(self.value_input)
        value_layout.addWidget(self.value_btn)
        opt_layout.addRow("Value to select", value_layout)

        opt_tab.setLayout(opt_layout)

        # ========== TAB 2: SETTINGS ========== 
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
        search_type = "css" if self.css_radio.isChecked() else "xpath"
        return {
            "selector": self.selector_input.text().strip(),
            "search_type": search_type,
            "value": self.value_input.text().strip(),
            "sleep": self.sleep_input.text().strip(),
            "timeout": self.timeout_input.text().strip(),
            "result": "success" if self.result_success.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.selector_input.setText(str(data.get("selector", "")))
        if data.get("search_type", "css") == "xpath":
            self.xpath_radio.setChecked(True)
        else:
            self.css_radio.setChecked(True)
        self.value_input.setText(str(data.get("value", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = str(data.get("result", "success"))
        self.result_success.setChecked(result == "success")
        self.result_fail.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_select_dropdown_config(parent=None, data=None):
    dialog = SelectDropdownDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
