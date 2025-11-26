from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTextEdit, QLabel, QGroupBox, QRadioButton, QComboBox, QStyle
)


class UpdateTagDialog(QDialog):
    """Node: Update Tag — cấu hình cập nhật tag."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Update Tag")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ==========
        opt_tab = QWidget()
        opt_tab_layout = QVBoxLayout()
        opt_tab.setLayout(opt_tab_layout)
        self.tag_rows = []
        # GroupBox for tags
        self.tags_group = QGroupBox("Tags to update")
        self.opt_layout = QVBoxLayout()
        self.opt_layout.setSpacing(8)
        self.tags_group.setLayout(self.opt_layout)
        opt_tab_layout.addWidget(self.tags_group)
        opt_tab_layout.addStretch()
        self.add_tag_row()  # Start with one row

        # ========== TAB 2: SETTINGS ==========
        set_tab = QWidget()
        set_layout = QVBoxLayout()
        form_layout = QVBoxLayout()
        # Sleep time row
        sleep_row = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_input.setFixedWidth(80)
        self.sleep_btn = QPushButton("")
        self.sleep_btn.setFixedWidth(32)
        sleep_row.addWidget(QLabel("Sleep time (seconds) before run this node (0 to disable)"), 3)
        sleep_row.addWidget(self.sleep_input, 1)
        sleep_row.addWidget(self.sleep_btn)
        form_layout.addLayout(sleep_row)
        # Timeout row
        timeout_row = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_input.setFixedWidth(80)
        self.timeout_btn = QPushButton("")
        self.timeout_btn.setFixedWidth(32)
        timeout_row.addWidget(QLabel("Timeout (seconds) runtime for this node (0 to disable)"), 3)
        timeout_row.addWidget(self.timeout_input, 1)
        timeout_row.addWidget(self.timeout_btn)
        form_layout.addLayout(timeout_row)
        # Result group
        result_group = QGroupBox("Result after run")
        result_layout = QHBoxLayout()
        self.result_success_radio = QRadioButton("Success node")
        self.result_fail_radio = QRadioButton("Fail node")
        self.result_success_radio.setChecked(True)
        result_layout.addWidget(self.result_success_radio)
        result_layout.addWidget(self.result_fail_radio)
        result_group.setLayout(result_layout)
        form_layout.addWidget(result_group)
        set_layout.addLayout(form_layout)
        set_tab.setLayout(set_layout)

        # ========== TAB 3: NOTE ==========
        note_tab = QWidget()
        note_layout = QVBoxLayout()
        note_layout.setContentsMargins(12, 12, 12, 12)
        note_layout.setSpacing(8)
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
        btn_layout.setSpacing(16)
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setMinimumWidth(90)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    def add_tag_row(self, tag_value=None):
        """Add a new tag row to the Options tab."""
        row_layout = QHBoxLayout()
        row_layout.setSpacing(6)
        # Tag name input
        tag_edit = QLineEdit()
        tag_edit.setPlaceholderText("Tag name")
        # Value input
        value_edit = QLineEdit()
        value_edit.setPlaceholderText("Tag value")
        # Variable button
        var_btn = QPushButton("{x}")
        var_btn.setFixedWidth(32)
        var_btn.clicked.connect(lambda: self.show_variable_menu(tag_edit, value_edit))
        # Add/remove buttons
        minus_btn = QPushButton()
        minus_btn.setFixedWidth(32)
        minus_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
        plus_btn = QPushButton()
        plus_btn.setFixedWidth(32)
        plus_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogNewFolder))
        minus_btn.clicked.connect(lambda: self.remove_tag_row(row_layout))
        plus_btn.clicked.connect(lambda: self.add_tag_row())
        # Add widgets to row
        row_layout.addWidget(tag_edit, 2)
        row_layout.addWidget(value_edit, 3)
        row_layout.addWidget(var_btn)
        row_layout.addWidget(minus_btn)
        row_layout.addWidget(plus_btn)
        self.opt_layout.addLayout(row_layout)
        self.tag_rows.append((row_layout, tag_edit, value_edit, var_btn, minus_btn, plus_btn))
        # Set initial values if provided
        if tag_value:
            tag_edit.setText(tag_value.get("tag", ""))
            value_edit.setText(tag_value.get("value", ""))

    def remove_tag_row(self, row_layout):
        for i, (layout, *_rest) in enumerate(self.tag_rows):
            if layout == row_layout:
                # Remove widgets from layout
                while layout.count():
                    item = layout.takeAt(0)
                    widget = item.widget()
                    if widget:
                        widget.deleteLater()
                self.opt_layout.removeItem(layout)
                self.tag_rows.pop(i)
                break

    def show_variable_menu(self, tag_edit, value_edit):
        # Placeholder: show a menu to select variable, set value_edit text
        # In real app, use QMenu or QDialog
        value_edit.setText("{PROFILE_ID}")

    def get_data(self):
        tags = []
        for _row in self.tag_rows:
            tag_edit = _row[1]
            value_edit = _row[2]
            tag = tag_edit.text()
            value = value_edit.text()
            if tag or value:
                tags.append({"tag": tag, "value": value})
        return {
            "tags": tags,
            "sleep_time": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        # Clear old rows
        for layout, *_ in self.tag_rows:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()
            self.opt_layout.removeItem(layout)
        self.tag_rows.clear()
        # Add new rows
        for tag_value in data.get("tags", []):
            self.add_tag_row(tag_value)
        if not data.get("tags"):  # If no tags, add one empty row
            self.add_tag_row()
        self.sleep_input.setText(data.get("sleep_time", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        result = data.get("result", "success")
        self.result_success_radio.setChecked(result == "success")
        self.result_fail_radio.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))