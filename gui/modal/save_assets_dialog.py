from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QFileDialog, QGroupBox, QRadioButton
)

class SaveAssetsDialog(QDialog):
    """Node: Save Assets — lưu file, ảnh, hoặc dữ liệu từ trang vào thư mục chỉ định."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Save Assets")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- Save asset by (radio group) ---
        self.asset_type_group = QGroupBox()
        asset_type_layout = QHBoxLayout()
        self.url_radio = QPushButton()
        self.url_radio = QRadioButton("URL")
        self.selector_radio = QRadioButton("Selector (image, video, audio)")
        self.base64_radio = QRadioButton("Base64")
        self.url_radio.setChecked(True)
        asset_type_layout.addWidget(self.url_radio)
        asset_type_layout.addWidget(self.selector_radio)
        asset_type_layout.addWidget(self.base64_radio)
        self.asset_type_group.setLayout(asset_type_layout)
        opt_layout.addRow("Save asset by", self.asset_type_group)

        # --- URL of asset ---
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit("")
        self.url_var_btn = QPushButton("{x}")
        self.url_var_btn.setFixedWidth(40)
        url_layout.addWidget(self.url_input)
        url_layout.addWidget(self.url_var_btn)
        opt_layout.addRow("URL of asset", url_layout)

        # --- Filename (Optional) ---
        filename_layout = QHBoxLayout()
        self.filename_input = QLineEdit("")
        self.filename_var_btn = QPushButton("{x}")
        self.filename_var_btn.setFixedWidth(40)
        filename_layout.addWidget(self.filename_input)
        filename_layout.addWidget(self.filename_var_btn)
        opt_layout.addRow("Filename (Optional)", filename_layout)

        # --- Output path ---
        output_layout = QHBoxLayout()
        self.output_input = QLineEdit("")
        self.output_var_btn = QPushButton("{x}")
        self.output_var_btn.setFixedWidth(40)
        self.output_path_btn = QPushButton()
        self.output_path_btn.setFixedWidth(32)
        self.output_path_btn.setText("📁")
        # Add import file icon for better recognition
        from PyQt6.QtGui import QIcon
        import os
        icon_path = os.path.join(os.path.dirname(__file__), "import_file.png")
        if os.path.exists(icon_path):
            self.output_path_btn.setIcon(QIcon(icon_path))
        self.output_path_btn.clicked.connect(self.browse_folder)
        output_layout.addWidget(self.output_input)
        output_layout.addWidget(self.output_var_btn)
        output_layout.addWidget(self.output_path_btn)
        opt_layout.addRow("Output path", output_layout)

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

        # File Name
        filename_layout = QHBoxLayout()
        self.filename_input = QLineEdit("")
        self.filename_btn = QPushButton("{x}")
        self.filename_btn.setFixedWidth(40)
        filename_layout.addWidget(self.filename_input)
        filename_layout.addWidget(self.filename_btn)
        settings_layout.addRow("File name (optional)", filename_layout)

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

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Path")
        if folder:
            self.output_input.setText(folder)

    # ---------- Data Handling ----------
    def get_data(self):
        if self.url_radio.isChecked():
            asset_type = "url"
        elif self.selector_radio.isChecked():
            asset_type = "selector"
        else:
            asset_type = "base64"
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "asset_type": asset_type,
            "url": self.url_input.text().strip(),
            "filename": self.filename_input.text().strip(),
            "output_path": self.output_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        asset_type = data.get("asset_type", "url")
        if asset_type == "url":
            self.url_radio.setChecked(True)
        elif asset_type == "selector":
            self.selector_radio.setChecked(True)
        else:
            self.base64_radio.setChecked(True)
        self.url_input.setText(str(data.get("url", "")))
        self.filename_input.setText(str(data.get("filename", "")))
        self.output_input.setText(str(data.get("output_path", "")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))


def open_save_assets_config(parent=None, data=None):
    dialog = SaveAssetsDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
