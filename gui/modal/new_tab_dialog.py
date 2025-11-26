from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QTabWidget, QWidget,
    QLineEdit, QPushButton, QRadioButton, QGroupBox, QTextEdit, QLabel, QMenu
)

class NewTabDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("New Tab")
        self.resize(600, 350)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # --- Options Tab ---
        opt_tab = QWidget()
        opt_layout = QFormLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https:")
        url_layout = QHBoxLayout()
        url_layout.addWidget(self.url_input)
        self.url_var_btn = QPushButton("{x}")
        url_layout.addWidget(self.url_var_btn)
        self.url_var_menu = QMenu()
        self.url_var_menu.addAction("PROFILE_ID")
        self.url_var_menu.addAction("PROFILE_NAME")
        self.url_var_btn.setMenu(self.url_var_menu)
        opt_layout.addRow("Url", url_layout)

        self.wait_time_input = QLineEdit("0")
        wait_layout = QHBoxLayout()
        wait_layout.addWidget(self.wait_time_input)
        self.wait_var_btn = QPushButton("{x}")
        wait_layout.addWidget(self.wait_var_btn)
        self.wait_var_menu = QMenu()
        self.wait_var_menu.addAction("PROFILE_ID")
        self.wait_var_menu.addAction("PROFILE_NAME")
        self.wait_var_btn.setMenu(self.wait_var_menu)
        opt_layout.addRow(QLabel("Wait time (milliseconds) - Default is wait until page loaded"), wait_layout)

        nav_label = QLabel("Wait for navigation")
        nav_group = QGroupBox()
        nav_layout = QHBoxLayout()
        self.radio_load = QRadioButton("Load")
        self.radio_dom = QRadioButton("DOMcontentloaded")
        self.radio_net0 = QRadioButton("Networkidle0")
        self.radio_net2 = QRadioButton("Networkidle2")
        nav_layout.addWidget(self.radio_load)
        nav_layout.addWidget(self.radio_dom)
        nav_layout.addWidget(self.radio_net0)
        nav_layout.addWidget(self.radio_net2)
        nav_group.setLayout(nav_layout)
        self.radio_net2.setChecked(True)
        opt_layout.addRow(nav_label, nav_group)
        opt_tab.setLayout(opt_layout)

        # --- Settings Tab ---
        set_tab = QWidget()
        set_layout = QFormLayout()
        self.sleep_input = QLineEdit("0")
        self.timeout_input = QLineEdit("30")
        set_layout.addRow("Sleep time (seconds)", self.sleep_input)
        set_layout.addRow("Timeout (seconds)", self.timeout_input)
        result_group = QGroupBox("Result")
        res_layout = QHBoxLayout()
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        res_layout.addWidget(self.success_radio)
        res_layout.addWidget(self.fail_radio)
        result_group.setLayout(res_layout)
        set_layout.addRow(result_group)
        set_tab.setLayout(set_layout)

        # --- Note Tab ---
        note_tab = QWidget()
        note_layout = QVBoxLayout()
        self.note_edit = QTextEdit()
        note_layout.addWidget(self.note_edit)
        note_tab.setLayout(note_layout)

        self.tabs.addTab(opt_tab, "Options")
        self.tabs.addTab(set_tab, "Settings")
        self.tabs.addTab(note_tab, "Note")

        # Bottom buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

        # Variable button dropdown: insert selected variable at cursor
        self.url_var_menu.triggered.connect(lambda action: self.insert_variable(self.url_input, action.text()))
        self.wait_var_menu.triggered.connect(lambda action: self.insert_variable(self.wait_time_input, action.text()))

        if data is not None:
            self.set_data(data)

    def insert_variable(self, line_edit, var_name):
        cursor = line_edit.cursorPosition()
        text = line_edit.text()
        var_text = f"{{{var_name}}}"
        new_text = text[:cursor] + var_text + text[cursor:]
        line_edit.setText(new_text)
        line_edit.setCursorPosition(cursor + len(var_text))

    def get_data(self):
        if self.radio_load.isChecked():
            nav = "load"
        elif self.radio_dom.isChecked():
            nav = "domcontentloaded"
        elif self.radio_net0.isChecked():
            nav = "networkidle0"
        else:
            nav = "networkidle2"
        return {
            "url": self.url_input.text(),
            "wait_time": self.wait_time_input.text(),
            "navigation_wait": nav,
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText()
        }

    def set_data(self, data):
        self.url_input.setText(str(data.get("url", "")))
        self.wait_time_input.setText(str(data.get("wait_time", "0")))
        nav = data.get("navigation_wait", "networkidle2")
        if nav == "load":
            self.radio_load.setChecked(True)
        elif nav == "domcontentloaded":
            self.radio_dom.setChecked(True)
        elif nav == "networkidle0":
            self.radio_net0.setChecked(True)
        else:
            self.radio_net2.setChecked(True)
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        if data.get("result") == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))






