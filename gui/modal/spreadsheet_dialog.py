from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QFormLayout, QPushButton,
    QLineEdit, QTextEdit, QFileDialog
)

class SpreadsheetDialog(QDialog):
    """Node: Spreadsheet — đọc, ghi, hoặc chỉnh sửa dữ liệu bảng tính (Excel, CSV)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Spreadsheet")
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
        self.file_btn = QPushButton("File")
        self.file_btn.setFixedWidth(80)
        self.file_btn.clicked.connect(self.browse_file)
        file_layout.addWidget(self.file_input)
        file_layout.addWidget(self.file_btn)
        opt_layout.addRow("Spreadsheet file path", file_layout)

        # --- Sheet Name ---
        sheet_layout = QHBoxLayout()
        self.sheet_input = QLineEdit("")
        self.sheet_btn = QPushButton("{x}")
        self.sheet_btn.setFixedWidth(40)
        sheet_layout.addWidget(self.sheet_input)
        sheet_layout.addWidget(self.sheet_btn)
        opt_layout.addRow("Sheet name (optional)", sheet_layout)

        # --- Action ---
        action_layout = QHBoxLayout()
        self.action_input = QLineEdit("")
        self.action_btn = QPushButton("{x}")
        self.action_btn.setFixedWidth(40)
        action_layout.addWidget(self.action_input)
        action_layout.addWidget(self.action_btn)
        opt_layout.addRow("Action (read/write/update)", action_layout)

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
        from PyQt6.QtWidgets import QGroupBox, QRadioButton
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
        from PyQt6.QtWidgets import QLabel
        row = QHBoxLayout()
        label_widget = QLabel(label)
        label_widget.setMinimumWidth(320)
        row.addWidget(label_widget)
        row.addLayout(widget_layout)
        return row

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Spreadsheet File")
        if file_path:
            self.file_input.setText(file_path)

    # ---------- Data Handling ----------
    def get_data(self):
        return {
            "file_path": self.file_input.text().strip(),
            "sheet_name": self.sheet_input.text().strip(),
            "action": self.action_input.text().strip(),
            "sleep_time": self.sleep_input.text().strip(),
            "timeout": self.timeout_input.text().strip(),
            "result_after_run": "success" if self.result_success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        self.file_input.setText(str(data.get("file_path", "")))
        self.sheet_input.setText(str(data.get("sheet_name", "")))
        self.action_input.setText(str(data.get("action", "")))
        self.sleep_input.setText(str(data.get("sleep_time", "0")))
        self.timeout_input.setText(str(data.get("timeout", "30")))
        result = data.get("result_after_run", "success")
        self.result_success_radio.setChecked(result == "success")
        self.result_fail_radio.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_spreadsheet_config(parent=None, data=None):
    dialog = SpreadsheetDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
