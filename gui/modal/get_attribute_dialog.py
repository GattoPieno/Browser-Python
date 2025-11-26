from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QGroupBox, QRadioButton, QTextEdit
)

class GetAttributeDialog(QDialog):
    """Node: Get Attribute — lấy thuộc tính của phần tử trên trang."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Get Attribute")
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

        # --- Attribute Name ---
        attr_layout = QHBoxLayout()
        self.attr_input = QLineEdit("")
        self.attr_btn = QPushButton("{x}")
        self.attr_btn.setFixedWidth(40)
        attr_layout.addWidget(self.attr_input)
        attr_layout.addWidget(self.attr_btn)
        opt_layout.addRow("Attribute name to get", attr_layout)

        # --- Variable Name ---
        var_layout = QHBoxLayout()
        self.var_input = QLineEdit("")
        self.var_btn = QPushButton("{x}")
        self.var_btn.setFixedWidth(40)
        var_layout.addWidget(self.var_input)
        var_layout.addWidget(self.var_btn)
        opt_layout.addRow("Variable name to store value", var_layout)

        opt_tab.setLayout(opt_layout)

        # ========== TAB 2: SETTINGS ========== 
        set_tab = QWidget()
        set_layout = QFormLayout()

        # Sleep
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_var_btn = QPushButton("{x}")
        self.sleep_var_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_var_btn)
        set_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)

        # Timeout
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_var_btn = QPushButton("{x}")
        self.timeout_var_btn.setFixedWidth(40)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_var_btn)
        set_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)

        # Result after run
        result_group = QGroupBox("Result after run")
        result_layout = QHBoxLayout()
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        self.success_radio.setChecked(True)
        result_layout.addWidget(self.success_radio)
        result_layout.addWidget(self.fail_radio)
        result_group.setLayout(result_layout)
        set_layout.addRow(result_group)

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
        search_type = "css" if self.css_radio.isChecked() else "xpath"
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "selector": self.selector_input.text().strip(),
            "search_type": search_type,
            "attribute": self.attr_input.text().strip(),
            "var_name": self.var_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.selector_input.setText(str(data.get("selector", "")))
        if data.get("search_type", "css") == "xpath":
            self.xpath_radio.setChecked(True)
        else:
            self.css_radio.setChecked(True)
        self.attr_input.setText(str(data.get("attribute", "")))
        self.var_input.setText(str(data.get("var_name", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        self.success_radio.setChecked(result == "success")
        self.fail_radio.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_get_attribute_config(parent=None, data=None):
    dialog = GetAttributeDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
