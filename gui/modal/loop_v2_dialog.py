from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout, QComboBox, QLineEdit, QPushButton, QLabel, QTextEdit, QHBoxLayout, QGroupBox, QRadioButton
)

class LoopV2Dialog(QDialog):
    """Loop V2 Node Dialog — supports For, While, Data types as shown in your images"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Loop V2 Node")
        self.resize(600, 420)

        main_layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # === OPTIONS TAB ===
        opt_tab = QWidget()
        self.opt_layout = QFormLayout(opt_tab)
        self.opt_layout.setSpacing(10)

        # Loop ID field
        loop_id_row = QHBoxLayout()
        self.loop_id_edit = QLineEdit()
        self.loop_id_edit.setPlaceholderText("Loop ID")
        self.loop_id_edit.setText("DSP_z")
        self.loop_id_edit.setMinimumHeight(32)
        self.loop_id_btn = QPushButton("{x}")
        self.loop_id_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.loop_id_btn.setFixedWidth(48)
        self.loop_id_btn.clicked.connect(self.show_loop_id_menu)
        loop_id_row.addWidget(self.loop_id_edit)
        loop_id_row.addWidget(self.loop_id_btn)
        loop_id_container = QWidget()
        loop_id_container.setLayout(loop_id_row)
        self.opt_layout.addRow(QLabel("Loop ID"), loop_id_container)

        # Loop type selector
        self.loop_type_combo = QComboBox()
        self.loop_type_combo.addItems(["For", "While", "Data"])
        self.loop_type_combo.currentTextChanged.connect(self.update_loop_fields)
        self.opt_layout.addRow(QLabel("Loop type"), self.loop_type_combo)

        # Placeholder widget for dynamic area
        self.dynamic_area = QWidget()
        self.dynamic_form = QFormLayout(self.dynamic_area)
        self.opt_layout.addRow(self.dynamic_area)

        self.fields = {}
        self.loop_type_combo.setCurrentText("For")
        self.update_loop_fields("For")

        self.tabs.addTab(opt_tab, "Options")

        # === SETTINGS TAB ===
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

        # Sleep time
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_input.setMinimumHeight(32)
        self.sleep_btn = QPushButton("{x}")
        self.sleep_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_btn)
        settings_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)

        # Timeout
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_input.setMinimumHeight(32)
        self.timeout_btn = QPushButton("{x}")
        self.timeout_btn.setFixedWidth(40)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_btn)
        settings_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)

        set_tab_layout.addWidget(settings_group)

        # Result after run group
        result_group = QGroupBox("Result after run")
        result_group.setStyleSheet("QGroupBox { border: 1px solid #d3d3d3; border-radius: 8px; margin-top: 8px; background: #fff; } ")
        result_layout = QHBoxLayout(result_group)
        self.result_success = QRadioButton("Success node")
        self.result_fail = QRadioButton("Fail node")
        self.result_success.setChecked(True)
        result_layout.addWidget(self.result_success)
        result_layout.addWidget(self.result_fail)
        set_tab_layout.addWidget(result_group)

        self.tabs.addTab(set_tab, "Settings")

        # === NOTE TAB ===
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)
        self.note_edit = QTextEdit()
        note_layout.addWidget(self.note_edit)
        self.tabs.addTab(note_tab, "Note")

        # Bottom buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        main_layout.addLayout(btn_layout)

        cancel_btn.clicked.connect(self.reject)
        save_btn.clicked.connect(self.accept)

    def show_loop_id_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.loop_id_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.loop_id_edit.setText("PROFILE_NAME"))
        menu.exec(self.loop_id_btn.mapToGlobal(self.loop_id_btn.rect().bottomLeft()))

    def add_field_with_var(self, label, placeholder):
        row = QHBoxLayout()
        combo = QComboBox()
        combo.setEditable(True)
        combo.addItems(["", "PROFILE_ID", "PROFILE_NAME"])
        combo.setPlaceholderText(placeholder)
        var_btn = QPushButton("{x}")
        var_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        var_btn.setFixedWidth(48)
        var_btn.clicked.connect(lambda: combo.setEditText("{PROFILE_NAME}"))
        row.addWidget(combo)
        row.addWidget(var_btn)
        container = QWidget()
        c_layout = QHBoxLayout(container)
        c_layout.setContentsMargins(0, 0, 0, 0)
        c_layout.addLayout(row)
        self.dynamic_form.addRow(QLabel(label), container)
        return combo

    def update_loop_fields(self, loop_type: str):
        # Clear previous dynamic fields
        while self.dynamic_form.count():
            item = self.dynamic_form.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self.fields.clear()
        if loop_type == "For":
            self.fields["for_from"] = self.add_field_with_var("For from value", "Enter number or insert variable")
            self.fields["for_to"] = self.add_field_with_var("For to value", "Enter number or insert variable")
        elif loop_type == "While":
            self.fields["variable"] = self.add_field_with_var("Variable", "Select left operand")
            op_combo = QComboBox()
            op_combo.addItems(["", "==", "!=", "<", "<=", ">", ">="])
            op_combo.setPlaceholderText("Please Select")
            self.dynamic_form.addRow(QLabel("Operator"), op_combo)
            self.fields["operator"] = op_combo
            self.fields["right_value"] = self.add_field_with_var("Variable or value", "Select right operand")
        elif loop_type == "Data":
            self.fields["spreadsheet_key"] = self.add_field_with_var("Spreadsheet ref key", "")

    def set_data(self, data: dict):
        self.loop_id_edit.setText(data.get("loop_id", "DSP_z"))
        loop_type = data.get("loop_type", "For")
        self.loop_type_combo.setCurrentText(loop_type)
        self.update_loop_fields(loop_type)
        if loop_type == "For":
            if "for_from" in data and self.fields.get("for_from"):
                self.fields["for_from"].setCurrentText(data["for_from"])
            if "for_to" in data and self.fields.get("for_to"):
                self.fields["for_to"].setCurrentText(data["for_to"])
        elif loop_type == "While":
            if "variable" in data and self.fields.get("variable"):
                self.fields["variable"].setCurrentText(data["variable"])
            if "operator" in data and self.fields.get("operator"):
                self.fields["operator"].setCurrentText(data["operator"])
            if "right_value" in data and self.fields.get("right_value"):
                self.fields["right_value"].setCurrentText(data["right_value"])
        elif loop_type == "Data":
            if "spreadsheet_key" in data and self.fields.get("spreadsheet_key"):
                self.fields["spreadsheet_key"].setCurrentText(data["spreadsheet_key"])
        self.sleep_input.setText(data.get("sleep", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        self.note_edit.setPlainText(data.get("note", ""))

    def get_data(self):
        data = {
            "loop_id": self.loop_id_edit.text(),
            "loop_type": self.loop_type_combo.currentText()
        }
        for key, widget in self.fields.items():
            if isinstance(widget, QComboBox):
                data[key] = widget.currentText()
        data["sleep"] = self.sleep_input.text()
        data["timeout"] = self.timeout_input.text()
        data["note"] = self.note_edit.toPlainText()
        return data
