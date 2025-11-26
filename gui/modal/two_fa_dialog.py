from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout,
    QLineEdit, QComboBox, QPushButton, QLabel, QTextEdit, QHBoxLayout,
    QGroupBox, QRadioButton
)

class TwoFADialog(QDialog):
    """Node: Two FA (Two-factor authentication) configuration dialog."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Two FA")
        self.resize(500, 400)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ===== TAB OPTIONS =====
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        opt_layout.setSpacing(8)

        self.method_combo = QComboBox()
        self.method_combo.addItems(["TOTP (App)", "SMS", "Email"])
        opt_layout.addRow(QLabel("Method"), self.method_combo)

        self.secret_edit = QLineEdit()
        self.secret_edit.setPlaceholderText("Secret / Code")
        opt_layout.addRow(QLabel("Secret / Code"), self.secret_edit)

        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("Phone (for SMS)")
        opt_layout.addRow(QLabel("Phone (SMS)"), self.phone_edit)

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("Email (for Email)")
        opt_layout.addRow(QLabel("Email (Email)") , self.email_edit)

        self.output_var = QComboBox()
        self.output_var.setEditable(True)
        self.output_var.setPlaceholderText("Output variable")
        self.output_var.addItems(["", "TWO_FA_CODE", "PROFILE_ID"])
        opt_layout.addRow(QLabel("Output variable"), self.output_var)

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
            "method": self.method_combo.currentText(),
            "secret": self.secret_edit.text(),
            "phone": self.phone_edit.text(),
            "email": self.email_edit.text(),
            "output_var": self.output_var.currentText(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.result_success.isChecked() else "fail",
            "note": self.note_edit.toPlainText(),
        }
