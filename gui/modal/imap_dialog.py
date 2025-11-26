from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QWidget, QFormLayout, QLineEdit, QComboBox, QCheckBox,
    QPushButton, QLabel, QTextEdit, QMenu, QSpinBox,
    QGroupBox, QRadioButton
)
import sys



class ImapDialog(QDialog):
    """Node: IMAP (Email) configuration with regex flags (g, i, m)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Email Service")
        self.resize(650, 620)

        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ===== TAB OPTIONS =====
        self.opt_tab = QWidget()
        self.opt_layout = QFormLayout(self.opt_tab)
        self.opt_layout.setSpacing(8)

        # Thêm lại tab Options vào QTabWidget (sau khi khởi tạo opt_tab)
        self.tabs.addTab(self.opt_tab, "Options")

        # Email service
        self.service_combo = QComboBox()
        self.service_combo.addItems(["Gmail", "Hotmail/Outlook", "Yahoo", "Custom"])
        self.opt_layout.addRow(QLabel("Email service"), self.service_combo)

        # --- helper to add field ---
        def add_field(label, placeholder):
            row = QHBoxLayout()
            edit = QLineEdit()
            edit.setPlaceholderText(placeholder)
            btn = QPushButton("{x}")
            btn.setFixedWidth(36)
            btn.clicked.connect(lambda: self.show_variable_menu(edit))
            row.addWidget(edit)
            row.addWidget(btn)
            self.opt_layout.addRow(QLabel(label), row)
            return edit

        self.email_edit = add_field("Email", "Your email")
        self.pass_edit = add_field("Password", "Your email password")
        self.refresh_edit = add_field("Refresh token (Optional)", "Your email refresh token")
        self.client_edit = add_field("Client ID (Optional)", "Your email client ID")
        self.mailbox_edit = add_field("Mailbox", "INBOX")

        # Checkboxes
        self.chk_unseen = QCheckBox("Unseen mail only")
        self.chk_markread = QCheckBox("Mark mail as read")
        self.chk_latest = QCheckBox("Get latest mail")
        self.chk_unseen.setChecked(True)
        self.chk_latest.setChecked(True)
        self.opt_layout.addRow(self.chk_unseen)
        self.opt_layout.addRow(self.chk_markread)
        self.opt_layout.addRow(self.chk_latest)

        # ---- Content mail contains (Regex + Flags button) ----
        regex_row = QHBoxLayout()
        self.regex_edit = QLineEdit()
        self.regex_edit.setPlaceholderText("/ Regex")
        self.regex_flags_btn = QPushButton("Flags")
        self.regex_flags_btn.setFixedWidth(60)
        self.regex_flags_btn.clicked.connect(self.show_flags_menu)
        regex_row.addWidget(self.regex_edit)
        regex_row.addWidget(self.regex_flags_btn)
        self.opt_layout.addRow(QLabel("Content mail contains"), regex_row)

        # Timeout
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(0, 600)
        self.timeout_spin.setValue(30)
        self.opt_layout.addRow(QLabel("Read mail timeout (seconds)"), self.timeout_spin)

        # Test button
        test_btn = QPushButton("Test")
        test_btn.setStyleSheet("background-color:#4a64ff;color:white;padding:4px 12px;border-radius:4px;")
        self.opt_layout.addRow(test_btn)

        # Output variables
        self.output_var = QComboBox()
        self.output_var.setEditable(True)
        self.output_var.setPlaceholderText("Select output variable")
        self.output_var.addItems(["", "PROFILE_ID", "PROFILE_NAME"])

        # Output subject variable
        self.subject_var = QComboBox()
        self.subject_var.setEditable(True)
        self.subject_var.setPlaceholderText("Output subject variable")
        self.subject_var.addItems(["", "PROFILE_ID", "PROFILE_NAME"])

        # Output content variable
        self.content_var = QComboBox()
        self.content_var.setEditable(True)
        self.content_var.setPlaceholderText("Output content variable")
        self.content_var.addItems(["", "PROFILE_ID", "PROFILE_NAME"])

        self.opt_layout.addRow(QLabel("Output variable"), self.output_var)
        self.opt_layout.addRow(QLabel("Output subject variable"), self.subject_var)
        self.opt_layout.addRow(QLabel("Output content variable"), self.content_var)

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
        note_layout = QVBoxLayout()
        self.note_edit = QTextEdit()
        note_layout.addWidget(self.note_edit)
        note_tab.setLayout(note_layout)
        self.tabs.addTab(note_tab, "Note")

        # Buttons bottom
        btns = QHBoxLayout()
        btns.addStretch()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

        cancel_btn.clicked.connect(self.reject)
        save_btn.clicked.connect(self.accept)

        # Regex flag states
        self.regex_flags = {"g": False, "i": False, "m": False}

    # --- {x} Variable menu ---
    def show_variable_menu(self, target):
        menu = QMenu(self)
        menu.addSection("Variables")
        menu.addAction("PROFILE_ID", lambda: target.setText("{PROFILE_ID}"))
        menu.addAction("PROFILE_NAME", lambda: target.setText("{PROFILE_NAME}"))
        menu.exec(self.mapToGlobal(target.pos()))

    # --- Regex Flags menu ---
    def show_flags_menu(self):
        menu = QMenu(self)
        menu.addAction("Global (g)", lambda: self.toggle_flag("g"))
        menu.addAction("Case insensitive (i)", lambda: self.toggle_flag("i"))
        menu.addAction("Multiline (m)", lambda: self.toggle_flag("m"))
        menu.exec(self.mapToGlobal(self.regex_flags_btn.pos()))

    def toggle_flag(self, flag):
        self.regex_flags[flag] = not self.regex_flags[flag]
        selected = [k for k, v in self.regex_flags.items() if v]
        text = "Flags"
        if selected:
            text += " (" + ",".join(selected) + ")"
        self.regex_flags_btn.setText(text)

    def get_data(self):
        return {
            "service": self.service_combo.currentText(),
            "email": self.email_edit.text(),
            "password": self.pass_edit.text(),
            "refresh_token": self.refresh_edit.text(),
            "client_id": self.client_edit.text(),
            "mailbox": self.mailbox_edit.text(),
            "unseen_only": self.chk_unseen.isChecked(),
            "mark_as_read": self.chk_markread.isChecked(),
            "get_latest": self.chk_latest.isChecked(),
            "regex": self.regex_edit.text(),
            "regex_flags": "".join([k for k, v in self.regex_flags.items() if v]),
            "timeout": self.timeout_spin.value(),
            "output_var": self.output_var.currentText(),
            "output_subject_var": self.subject_var.currentText(),
            "output_content_var": self.content_var.currentText(),
            "note": self.note_edit.toPlainText(),
        }


# --- Test Run ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    dlg = ImapDialog()
    if dlg.exec():
        print(dlg.get_data())
