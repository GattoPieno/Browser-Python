from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QFileDialog, QGroupBox, QRadioButton
)

class WriteFileDialog(QDialog):
    """Node: Write File — ghi nội dung vào file từ biến hoặc text."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Write File")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_layout = QFormLayout()

        # --- File Path ---
        file_layout = QHBoxLayout()
        self.file_input = QLineEdit("")
        self.file_btn = QPushButton("Browse")
        self.file_btn.setFixedWidth(80)
        self.file_btn.clicked.connect(self.browse_file)
        file_layout.addWidget(self.file_input)
        file_layout.addWidget(self.file_btn)
        opt_layout.addRow("File path to write", file_layout)

        # --- Content ---
        content_layout = QHBoxLayout()
        self.content_input = QLineEdit("")
        self.content_btn = QPushButton("{x}")
        self.content_btn.setFixedWidth(40)
        content_layout.addWidget(self.content_input)
        content_layout.addWidget(self.content_btn)
        opt_layout.addRow("Content (variable or text)", content_layout)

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

        # Encoding
        encoding_layout = QHBoxLayout()
        self.encoding_input = QLineEdit("utf-8")
        self.encoding_input.setMinimumHeight(32)
        self.encoding_btn = QPushButton("{x}")
        self.encoding_btn.setFixedWidth(40)
        encoding_layout.addWidget(self.encoding_input)
        encoding_layout.addWidget(self.encoding_btn)
        settings_layout.addRow("File encoding (e.g. utf-8)", encoding_layout)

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

    def browse_file(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Select File to Write")
        if file_path:
            self.file_input.setText(file_path)

    # ---------- Data Handling ----------
    def get_data(self):
        result = "success" if self.success_radio.isChecked() else "fail"
        return {
            "file_path": self.file_input.text().strip(),
            "content": self.content_input.text().strip(),
            "encoding": self.encoding_input.text().strip(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": result,
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.file_input.setText(str(data.get("file_path", "")))
        self.content_input.setText(str(data.get("content", "")))
        self.encoding_input.setText(str(data.get("encoding", "utf-8")))
        self.sleep_input.setText(str(data.get("sleep", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result", "success")
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)
        self.note_edit.setText(data.get("note", ""))


def open_write_file_config(parent=None, data=None):
    dialog = WriteFileDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
