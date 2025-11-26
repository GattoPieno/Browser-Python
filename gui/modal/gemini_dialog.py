from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QFileDialog, QGroupBox, QRadioButton, QLabel, QComboBox
)

class GeminiDialog(QDialog):
    """Node: Gemini — gọi API Gemini hoặc thực hiện tác vụ AI."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gemini")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- API Key ---
        api_layout = QHBoxLayout()
        self.api_input = QLineEdit("")
        self.api_input.setPlaceholderText("Enter API Key")
        self.api_btn = QPushButton("{x}")
        self.api_btn.setFixedWidth(40)
        api_layout.addWidget(self.api_input)
        api_layout.addWidget(self.api_btn)
        opt_layout.addRow("API key", api_layout)

        # --- Output type ---
        output_type_layout = QHBoxLayout()
        self.output_text_radio = QRadioButton("Text")
        self.output_image_radio = QRadioButton("Image")
        self.output_text_radio.setChecked(True)
        output_type_layout.addWidget(self.output_text_radio)
        output_type_layout.addWidget(self.output_image_radio)
        opt_layout.addRow("Output content", output_type_layout)

        # --- Model ---
        model_layout = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "Gemini 2.0 Flash",
            "Gemini 2.0 Flash-Lite Preview",
            "Gemini 1.5 Flash-8B",
            "Gemini 1.5 Flash",
            "Gemini 1.5 Pro",
            "Text Embedding",
            "Gemini 2.0 Flash Exp Image Generation",
            "Custom"
        ])
        model_layout.addWidget(self.model_combo)
        opt_layout.addRow("Model", model_layout)

        # --- Content ---
        content_layout = QHBoxLayout()
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("Enter content")
        self.content_btn = QPushButton("{x}")
        self.content_btn.setFixedWidth(40)
        content_layout.addWidget(self.content_edit)
        content_layout.addWidget(self.content_btn)
        opt_layout.addRow("Content", content_layout)

        # --- Image path (optional) ---
        image_layout = QHBoxLayout()
        self.image_input = QLineEdit("")
        self.image_input.setPlaceholderText("Image path (Optional)")
        self.image_btn = QPushButton("{x}")
        self.image_btn.setFixedWidth(40)
        self.image_file_btn = QPushButton()
        self.image_file_btn.setFixedWidth(32)
        self.image_file_btn.setText("📁")
        self.image_file_btn.clicked.connect(self.browse_image)
        image_layout.addWidget(self.image_input)
        image_layout.addWidget(self.image_btn)
        image_layout.addWidget(self.image_file_btn)
        opt_layout.addRow("Image path (Optional)", image_layout)

        # --- Output variable ---
        self.output_var_combo = QComboBox()
        self.output_var_combo.setEditable(False)
        self.output_var_combo.addItem("Please Select")
        self.output_var_combo.insertSeparator(1)
        self.output_var_combo.addItem("Variables")
        self.output_var_combo.addItems([
            "PROFILE_ID",
            "PROFILE_NAME",
            "EMAIL",
            "PHONE",
            "CUSTOM_VAR_1",
            "CUSTOM_VAR_2"
        ])
        opt_layout.addRow("Output variable", self.output_var_combo)

        opt_tab.setLayout(opt_layout)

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

    def _form_row(self, label, widget_layout):
        row = QHBoxLayout()
        label_widget = QLabel(label)
        label_widget.setMinimumWidth(320)
        row.addWidget(label_widget)
        row.addLayout(widget_layout)
        return row

    def browse_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image File")
        if file_path:
            self.image_input.setText(file_path)

    # ---------- Data Handling ----------
    def get_data(self):
        return {
            "api_key": self.api_input.text().strip(),
            "output_type": "text" if self.output_text_radio.isChecked() else "image",
            "model": self.model_combo.currentText(),
            "content": self.content_edit.toPlainText(),
            "image_path": self.image_input.text().strip(),
            "output_variable": self.output_var_combo.currentText() if self.output_var_combo.currentIndex() > 0 else "",
            "sleep_time": self.sleep_input.text().strip(),
            "timeout": self.timeout_input.text().strip(),
            "result_after_run": "success" if self.result_success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.api_input.setText(str(data.get("api_key", "")))
        output_type = data.get("output_type", "text")
        self.output_text_radio.setChecked(output_type == "text")
        self.output_image_radio.setChecked(output_type == "image")
        model = str(data.get("model", "Gemini 2.0 Flash"))
        idx = self.model_combo.findText(model)
        self.model_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.content_edit.setText(data.get("content", ""))
        self.image_input.setText(data.get("image_path", ""))
        output_var = str(data.get("output_variable", ""))
        idx_var = self.output_var_combo.findText(output_var)
        self.output_var_combo.setCurrentIndex(idx_var if idx_var >= 0 else 0)
        self.sleep_input.setText(str(data.get("sleep_time", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result_after_run", "success")
        self.result_success_radio.setChecked(result == "success")
        self.result_fail_radio.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_gemini_config(parent=None, data=None):
    dialog = GeminiDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
