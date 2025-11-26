from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QLabel, QComboBox
)

class OpenAIDialog(QDialog):
    """Node: OpenAI — gọi API hoặc thực hiện tác vụ AI."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("OpenAI")
        self.resize(700, 430)
        self._main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        self._main_layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ========== 
        self.opt_tab = QWidget()
        self.opt_layout = QVBoxLayout()
        self.opt_tab.setLayout(self.opt_layout)

        # API Key
        api_layout = QHBoxLayout()
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("Enter API Key")
        api_layout.addWidget(QLabel("API key"))
        api_layout.addWidget(self.api_key_input)
        api_var_btn = QPushButton("{x}")
        api_var_btn.setFixedWidth(32)
        api_layout.addWidget(api_var_btn)
        self.opt_layout.addLayout(api_layout)

        # Output type
        output_type_layout = QHBoxLayout()
        output_type_layout.addWidget(QLabel("Output type"))
        self.output_type_text_radio = QRadioButton("Text")
        self.output_type_image_radio = QRadioButton("Image")
        self.output_type_text_radio.setChecked(True)
        output_type_layout.addWidget(self.output_type_text_radio)
        output_type_layout.addWidget(self.output_type_image_radio)
        self.opt_layout.addLayout(output_type_layout)

        # Model dropdown
        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("Model"))
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "GPT-3.5 Turbo",
            "GPT-4",
            "GPT-4 Turbo",
            "GPT-4o",
            "GPT-4o Mini",
            "Custom"
        ])
        model_layout.addWidget(self.model_combo)
        self.opt_layout.addLayout(model_layout)

        # Content
        content_layout = QHBoxLayout()
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("Enter content")
        content_layout.addWidget(QLabel("Content"))
        content_layout.addWidget(self.content_edit)
        content_var_btn = QPushButton("{x}")
        content_var_btn.setFixedWidth(32)
        content_layout.addWidget(content_var_btn)
        self.opt_layout.addLayout(content_layout)

        # Output variable
        output_var_layout = QHBoxLayout()
        output_var_layout.addWidget(QLabel("Output variable"))
        self.output_var_combo = QComboBox()
        self.output_var_combo.setEditable(True)
        self.output_var_combo.setPlaceholderText("Please Select")
        output_var_layout.addWidget(self.output_var_combo)
        self.opt_layout.addLayout(output_var_layout)

        self.tabs.addTab(self.opt_tab, "Options")

        # ========== TAB 2: SETTINGS ==========
        set_tab = QWidget()
        set_layout = QVBoxLayout()

        # --- Sleep time ---
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_btn = QPushButton("")
        self.sleep_btn.setFixedWidth(32)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_btn)
        set_layout.addLayout(self._form_row("Sleep time (seconds) before run this node (0 to disable)", sleep_layout))

        # --- Timeout ---
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_btn = QPushButton("")
        self.timeout_btn.setFixedWidth(32)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_btn)
        set_layout.addLayout(self._form_row("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout))

        # --- Result after run ---
        result_group = QGroupBox("Result after run")
        result_layout = QHBoxLayout()
        self.result_success_radio = QRadioButton("Success node")
        self.result_fail_radio = QRadioButton("Fail node")
        self.result_success_radio.setChecked(True)
        result_layout.addWidget(self.result_success_radio)
        result_layout.addWidget(self.result_fail_radio)
        result_group.setLayout(result_layout)
        set_layout.addWidget(result_group)

        set_tab.setLayout(set_layout)

        # ========== TAB 3: NOTE ==========
        note_tab = QWidget()
        note_layout = QVBoxLayout()
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Write note for this node...")
        note_layout.addWidget(self.note_edit)
        note_tab.setLayout(note_layout)

        # ---------- Add Tabs ----------
        self.tabs.addTab(self.opt_tab, "Options")
        self.tabs.addTab(set_tab, "Settings")
        self.tabs.addTab(note_tab, "Note")
        # ========== Save & Cancel Buttons ========== 
        btn_layout = QHBoxLayout()
        btn_layout.addStretch(1)
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        self._main_layout.addLayout(btn_layout)
        # Connect Save/Cancel buttons to dialog actions
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)
    def _form_row(self, label, widget_layout):
        row = QHBoxLayout()
        label_widget = QLabel(label)
        label_widget.setMinimumWidth(320)
        row.addWidget(label_widget)
        row.addLayout(widget_layout)
        return row

    # ---------- Data Handling ----------
    def set_data(self, data):
        """
        Populate dialog fields from the provided data dictionary.
        """
        if not isinstance(data, dict):
            return
        self.api_key_input.setText(data.get("api_key", ""))
        self.output_type_text_radio.setChecked(data.get("output_type", "text") == "text")
        self.output_type_image_radio.setChecked(data.get("output_type", "text") == "image")
        model = data.get("model", "GPT-3.5 Turbo")
        idx = self.model_combo.findText(model)
        if idx != -1:
            self.model_combo.setCurrentIndex(idx)
        self.content_edit.setPlainText(data.get("content", ""))
        self.output_var_combo.setEditText(data.get("output_var", ""))
        self.sleep_input.setText(str(data.get("sleep_time", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        self.result_success_radio.setChecked(data.get("result", "success") == "success")
        self.result_fail_radio.setChecked(data.get("result", "success") == "fail")
        self.note_edit.setPlainText(data.get("note", ""))

    def get_data(self):
        """
        Collect current dialog field values into a dictionary.
        """
        return {
            "api_key": self.api_key_input.text(),
            "output_type": "text" if self.output_type_text_radio.isChecked() else "image",
            "model": self.model_combo.currentText(),
            "content": self.content_edit.toPlainText(),
            "output_var": self.output_var_combo.currentText(),
            "sleep_time": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText()
        }


def open_open_ai_config(parent=None, data=None):
    dialog = OpenAIDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
