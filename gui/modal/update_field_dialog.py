from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTextEdit, QLabel, QGroupBox, QRadioButton, QComboBox, QStyle
)


class UpdateFieldDialog(QDialog):
    """Node: Update Field — cấu hình cập nhật trường."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Update Field")
        self.resize(700, 430)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ========== TAB 1: OPTIONS ========== 
        opt_tab = QWidget()
        opt_tab_layout = QVBoxLayout()
        opt_tab.setLayout(opt_tab_layout)
        self.field_rows = []
        # GroupBox for fields
        self.fields_group = QGroupBox("Fields to update")
        self.opt_layout = QVBoxLayout()
        self.opt_layout.setSpacing(8)
        self.fields_group.setLayout(self.opt_layout)
        opt_tab_layout.addWidget(self.fields_group)
        opt_tab_layout.addStretch()
        self.add_field_row()  # Start with one row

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
    # Removed unused minus_btn and plus_btn from __init__
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setMinimumWidth(90)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    def add_field_row(self, field_value=None):
        """Add a new field row to the Options tab."""
        row_layout = QHBoxLayout()
        row_layout.setSpacing(6)
        # Field selector
        field_combo = QComboBox()
        field_combo.setEditable(True)
        field_combo.setPlaceholderText("Select field")
        field_combo.addItem("")
        field_combo.addItem("PROFILE_ID")
        field_combo.addItem("PROFILE_NAME")
        # Value input
        value_edit = QLineEdit()
        value_edit.setPlaceholderText("Input value")
        # Variable button
        var_btn = QPushButton("{x}")
        var_btn.setFixedWidth(32)
        var_btn.clicked.connect(lambda: self.show_variable_menu(field_combo, value_edit))
        # Add/remove buttons
        minus_btn = QPushButton()
        minus_btn.setFixedWidth(32)
        minus_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
        plus_btn = QPushButton()
        plus_btn.setFixedWidth(32)
        plus_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogNewFolder))
        minus_btn.clicked.connect(lambda: self.remove_field_row(row_layout))
        plus_btn.clicked.connect(lambda: self.add_field_row())
        # Add widgets to row
        row_layout.addWidget(field_combo, 2)
        row_layout.addWidget(value_edit, 3)
        row_layout.addWidget(var_btn)
        row_layout.addWidget(minus_btn)
        row_layout.addWidget(plus_btn)
        self.opt_layout.addLayout(row_layout)
        self.field_rows.append((row_layout, field_combo, value_edit, var_btn, minus_btn, plus_btn))
        # Set initial values if provided
        if field_value:
            field_combo.setCurrentText(field_value.get("field", ""))
            value_edit.setText(field_value.get("value", ""))
    
        # ...existing code...

    def remove_field_row(self, row_layout):
        for i, (layout, *_rest) in enumerate(self.field_rows):
            if layout == row_layout:
                # Remove widgets from layout
                while layout.count():
                    item = layout.takeAt(0)
                    widget = item.widget()
                    if widget:
                        widget.deleteLater()
                self.opt_layout.removeItem(layout)
                self.field_rows.pop(i)
                break

    def show_variable_menu(self, field_combo, value_edit):
        # Placeholder: show a menu to select variable, set value_edit text
        # In real app, use QMenu or QDialog
        value_edit.setText("{PROFILE_ID}")

    def _form_row(self, label_text, widget_or_layout):
        row = QHBoxLayout()
        label = QLabel(label_text)
        label.setMinimumWidth(220)
        row.addWidget(label)
        if isinstance(widget_or_layout, QHBoxLayout):
            row.addLayout(widget_or_layout)
        else:
            row.addWidget(widget_or_layout)
        return row

    def get_data(self):
        fields = []
        for _row in self.field_rows:
            field_combo = _row[1]
            value_edit = _row[2]
            field = field_combo.currentText()
            value = value_edit.text()
            if field or value:
                fields.append({"field": field, "value": value})
        return {
            "fields": fields,
            "sleep_time": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success_radio.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }

    def set_data(self, data):
        # Clear old rows
        for layout, *_ in self.field_rows:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()
            self.opt_layout.removeItem(layout)
        self.field_rows.clear()
        # Add new rows
        for field_value in data.get("fields", []):
            self.add_field_row(field_value)
        if not data.get("fields"):  # If no fields, add one empty row
            self.add_field_row()
        self.sleep_input.setText(data.get("sleep_time", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        result = data.get("result", "success")
        self.result_success_radio.setChecked(result == "success")
        self.result_fail_radio.setChecked(result == "fail")
        self.note_edit.setText(data.get("note", ""))


def open_update_field_config(parent=None, data=None):
    dialog = UpdateFieldDialog(parent)
    if data:
        dialog.set_data(data)
    if dialog.exec():
        return dialog.get_data()
    return None
