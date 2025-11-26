from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QGroupBox, QRadioButton, QTextEdit,
    QLabel, QCheckBox, QSlider
)
from PyQt6.QtCore import Qt

class TypeTextDialog(QDialog):
    """Node: Type Text — nhập văn bản vào trường hoặc vị trí."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Type Text")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QVBoxLayout()

        # Selector type radios
        selector_type_layout = QHBoxLayout()
        selector_type_label = QLabel("Selector type (Optional)")
        selector_type_layout.addWidget(selector_type_label)
        self.xpath_radio = QRadioButton("XPath")
        self.css_radio = QRadioButton("CSS")
        self.text_radio = QRadioButton("Text")
        self.xpath_radio.setChecked(True)
        selector_type_layout.addWidget(self.xpath_radio)
        selector_type_layout.addWidget(self.css_radio)
        selector_type_layout.addWidget(self.text_radio)
        selector_type_layout.addStretch()
        opt_layout.addLayout(selector_type_layout)

        # Selector input
        selector_layout = QHBoxLayout()
        self.selector_input = QLineEdit("")
        self.selector_btn = QPushButton("{x}")
        self.selector_btn.setFixedWidth(40)
        selector_layout.addWidget(self.selector_input)
        selector_layout.addWidget(self.selector_btn)
        opt_layout.addWidget(QLabel("Selector"))
        opt_layout.addLayout(selector_layout)

        # Text input (multiline)
        text_layout = QHBoxLayout()
        self.text_edit = QTextEdit("")
        self.text_edit.setPlaceholderText("Text to type")
        self.text_btn = QPushButton("{x}")
        self.text_btn.setFixedWidth(40)
        text_layout.addWidget(self.text_edit)
        text_layout.addWidget(self.text_btn)
        opt_layout.addWidget(QLabel("Text"))
        opt_layout.addLayout(text_layout)

        # Type as human checkbox
        self.type_human_checkbox = QCheckBox("Type as human")
        self.type_human_checkbox.setChecked(True)
        opt_layout.addWidget(self.type_human_checkbox)

        # Speed slider
        speed_layout = QHBoxLayout()
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(1)
        self.speed_slider.setMaximum(100)
        self.speed_slider.setValue(50)
        speed_layout.addWidget(self.speed_slider)
        opt_layout.addWidget(QLabel("Speed"))
        opt_layout.addLayout(speed_layout)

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
        selector_type = "xpath" if self.xpath_radio.isChecked() else ("css" if self.css_radio.isChecked() else "text")
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "selector_type": selector_type,
            "selector": self.selector_input.text().strip(),
            "text": self.text_edit.toPlainText().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        selector_type = data.get("selector_type", "xpath")
        self.xpath_radio.setChecked(selector_type == "xpath")
        self.css_radio.setChecked(selector_type == "css")
        self.text_radio.setChecked(selector_type == "text")
        self.selector_input.setText(str(data.get("selector", "")))
        self.text_edit.setText(str(data.get("text", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        self.success_radio.setChecked(result == "success")
        self.fail_radio.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_type_text_config(parent=None, data=None):
    dialog = TypeTextDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None


            # ========== TAB 3: NOTE ========== 
