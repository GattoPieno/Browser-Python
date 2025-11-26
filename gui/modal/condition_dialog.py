from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout,
    QLineEdit, QComboBox, QPushButton, QLabel, QTextEdit, QHBoxLayout,
    QGroupBox, QRadioButton
)

class ConditionDialog(QDialog):
    def set_data(self, params):
        if not params:
            return
        self.condition_edit.setText(params.get("condition", ""))
        self.true_var.setCurrentText(params.get("true_var", ""))
        self.false_var.setCurrentText(params.get("false_var", ""))
        self.sleep_input.setText(str(params.get("sleep", "0")))
        self.timeout_input.setText(str(params.get("timeout", "30")))
        result = params.get("result", "success")
        self.result_success_radio.setChecked(result == "success")
        self.result_fail_radio.setChecked(result == "fail")
        self.note_edit.setPlainText(params.get("note", ""))
    """Node: Condition (If/Else) configuration dialog."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Condition")
        self.resize(500, 400)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ===== TAB OPTIONS =====
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        opt_layout.setSpacing(8)

        self.condition_edit = QLineEdit()
        self.condition_edit.setPlaceholderText("Enter condition (e.g. x > 5)")
        opt_layout.addRow(QLabel("Condition"), self.condition_edit)

        self.true_var = QComboBox()
        self.true_var.setEditable(True)
        self.true_var.setPlaceholderText("True branch output variable")
        opt_layout.addRow(QLabel("True branch output"), self.true_var)

        self.false_var = QComboBox()
        self.false_var.setEditable(True)
        self.false_var.setPlaceholderText("False branch output variable")
        opt_layout.addRow(QLabel("False branch output"), self.false_var)

        self.tabs.addTab(opt_tab, "Options")

        # ===== TAB SETTINGS =====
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
        self.sleep_btn = QPushButton("")
        self.sleep_btn.setFixedWidth(32)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_btn)
        settings_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)

        # Timeout
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_input.setMinimumHeight(32)
        self.timeout_btn = QPushButton("")
        self.timeout_btn.setFixedWidth(32)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_btn)
        settings_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)

        set_tab_layout.addWidget(settings_group)

        # Result after run group
        result_group = QGroupBox("Result after run")
        result_group.setStyleSheet("QGroupBox { border: 1px solid #d3d3d3; border-radius: 8px; margin-top: 8px; background: #fff; } ")
        result_layout = QHBoxLayout(result_group)
        self.result_success_radio = QRadioButton("Success node")
        self.result_fail_radio = QRadioButton("Fail node")
        self.result_success_radio.setChecked(True)
        result_layout.addWidget(self.result_success_radio)
        result_layout.addWidget(self.result_fail_radio)
        set_tab_layout.addWidget(result_group)

        self.tabs.addTab(set_tab, "Settings")

        # ===== TAB NOTE =====
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Write note for this node...")
        note_layout.addWidget(self.note_edit)
        self.tabs.addTab(note_tab, "Note")

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    def get_data(self):
        return {
            "condition": self.condition_edit.text(),
            "true_var": self.true_var.currentText(),
            "false_var": self.false_var.currentText(),
            "note": self.note_edit.toPlainText(),
        }
