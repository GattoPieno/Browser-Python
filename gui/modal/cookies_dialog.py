from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QGroupBox, QRadioButton, QFileDialog
)

class CookiesDialog(QDialog):
    """Node: Cookies — lấy hoặc thiết lập cookies của trình duyệt/tab."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Cookies")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        self.opt_tab = QWidget()
        self.opt_layout = QFormLayout()

        # --- Action group ---
        self.action_group = QGroupBox("Action")
        self.action_radio_layout = QHBoxLayout()
        self.import_radio = QRadioButton("Import")
        self.export_radio = QRadioButton("Export")
        self.clear_radio = QRadioButton("Clear")
        self.import_radio.setChecked(True)
        self.action_radio_layout.addWidget(self.import_radio)
        self.action_radio_layout.addWidget(self.export_radio)
        self.action_radio_layout.addWidget(self.clear_radio)
        self.action_group.setLayout(self.action_radio_layout)
        self.opt_layout.addRow(self.action_group)

        # --- Input data type group ---
        self.datatype_group = QGroupBox("Input data type")
        self.datatype_radio_layout = QHBoxLayout()
        self.file_radio = QRadioButton("File")
        self.text_radio = QRadioButton("Text")
        self.file_radio.setChecked(True)
        self.datatype_radio_layout.addWidget(self.file_radio)
        self.datatype_radio_layout.addWidget(self.text_radio)
        self.datatype_group.setLayout(self.datatype_radio_layout)
        self.opt_layout.addRow(self.datatype_group)

        # --- Input file path ---
        self.file_layout = QHBoxLayout()
        self.file_input = QLineEdit("")
        self.file_var_btn = QPushButton("{x}")
        self.file_var_btn.setFixedWidth(40)
        self.file_picker_btn = QPushButton()
        self.file_picker_btn.setFixedWidth(32)
        self.file_picker_btn.setText("📁")
        # Add import file icon for better recognition
        from PyQt6.QtGui import QIcon
        import os
        icon_path = os.path.join(os.path.dirname(__file__), "import_file.png")
        if os.path.exists(icon_path):
            self.file_picker_btn.setIcon(QIcon(icon_path))
        self.file_picker_btn.clicked.connect(self.browse_file)
        self.file_layout.addWidget(self.file_input)
        self.file_layout.addWidget(self.file_var_btn)
        self.file_layout.addWidget(self.file_picker_btn)
        self.opt_layout.addRow("Input file path (JSON)", self.file_layout)

        self.opt_tab.setLayout(self.opt_layout)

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

        # Sleep time (seconds) before run
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_input.setMinimumHeight(32)
        self.sleep_var_btn = QPushButton("{x}")
        self.sleep_var_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_var_btn)
        settings_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)

        # Timeout (seconds) runtime for this node
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_input.setMinimumHeight(32)
        self.timeout_var_btn = QPushButton("{x}")
        self.timeout_var_btn.setFixedWidth(40)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_var_btn)
        settings_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)

        # Output Variable
        output_layout = QHBoxLayout()
        self.output_input = QLineEdit("")
        self.output_btn = QPushButton("{x}")
        self.output_btn.setFixedWidth(40)
        output_layout.addWidget(self.output_input)
        output_layout.addWidget(self.output_btn)
        settings_layout.addRow("Output variable name (for get)", output_layout)

        # Result after run
        result_group = QGroupBox()
        result_group.setStyleSheet("QGroupBox { border: 1px solid #e0e0e0; border-radius: 6px; margin-top: 8px; background: #fff; } ")
        result_layout = QHBoxLayout()
        result_layout.setSpacing(40)
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        self.success_radio.setChecked(True)
        result_layout.addWidget(self.success_radio)
        result_layout.addWidget(self.fail_radio)
        result_group.setLayout(result_layout)
        settings_layout.addRow("Result after run", result_group)

        set_tab_layout.addWidget(settings_group)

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

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Cookie JSON File", "", "JSON Files (*.json);;All Files (*)")
        if file_path:
            self.file_input.setText(file_path)

    # ---------- Data Handling ----------
    def get_data(self):
        if self.import_radio.isChecked():
            action = "import"
        elif self.export_radio.isChecked():
            action = "export"
        else:
            action = "clear"

        datatype = "file" if self.file_radio.isChecked() else "text"
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "action": action,
            "input_type": datatype,
            "file_path": self.file_input.text().strip(),
            "output": self.output_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        action = data.get("action", "import")
        if action == "import":
            self.import_radio.setChecked(True)
        elif action == "export":
            self.export_radio.setChecked(True)
        else:
            self.clear_radio.setChecked(True)

        input_type = data.get("input_type", "file")
        if input_type == "file":
            self.file_radio.setChecked(True)
        else:
            self.text_radio.setChecked(True)

        self.file_input.setText(str(data.get("file_path", "")))
        self.output_input.setText(str(data.get("output", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))


def open_cookies_config(parent=None, data=None):
    dialog = CookiesDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
