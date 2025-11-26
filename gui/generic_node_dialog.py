from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTabWidget, QWidget, QCheckBox, QLabel, QHBoxLayout, QPushButton

class GenericNodeDialog(QDialog):
    def __init__(self, node, parent=None):
        super().__init__(parent)
        self.node = node
        self.setWindowTitle(node.title)
        self.setMinimumSize(600, 400)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        self.options_tab = self._create_options_tab()
        self.settings_tab = QWidget()  # Placeholder for settings
        self.note_tab = QWidget()      # Placeholder for note
        self.tabs.addTab(self.options_tab, "Options")
        self.tabs.addTab(self.settings_tab, "Settings")
        self.tabs.addTab(self.note_tab, "Note")
        layout.addWidget(self.tabs)
        # Save/Cancel buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def _create_options_tab(self):
        tab = QWidget()
        vbox = QVBoxLayout(tab)
        # Emulate human-like mouse option (only for Start node)
        if getattr(self.node, 'node_type', None) == 'start':
            label = QLabel("Emulate human-like mouse")
            label.setStyleSheet("font-weight: bold; margin-bottom: 8px;")
            vbox.addWidget(label)
            self.mouse_checkbox = QCheckBox("Enable")
            self.mouse_checkbox.setChecked(bool(self.node.params.get('emulate_human_mouse', False)))
            vbox.addWidget(self.mouse_checkbox)
            vbox.addStretch()
        return tab

    def accept(self):
        # Save checkbox state to node params
        if getattr(self.node, 'node_type', None) == 'start':
            self.node.params['emulate_human_mouse'] = self.mouse_checkbox.isChecked()
        super().accept()
