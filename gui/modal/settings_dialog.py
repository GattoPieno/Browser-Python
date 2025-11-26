from PyQt6.QtWidgets import QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton

class SettingsDialog(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # General Tab
        general_tab = QWidget()
        general_layout = QVBoxLayout(general_tab)
        lang_layout = QHBoxLayout()
        lang_label = QLabel("Language")
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["English", "Vietnamese", "French", "German", "Chinese"])
        lang_layout.addWidget(lang_label)
        lang_layout.addWidget(self.lang_combo)
        general_layout.addLayout(lang_layout)
        theme_layout = QHBoxLayout()
        theme_label = QLabel("Theme")
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Light", "Dark", "System"])
        theme_layout.addWidget(theme_label)
        theme_layout.addWidget(self.theme_combo)
        general_layout.addLayout(theme_layout)
        self.tabs.addTab(general_tab, "General")

        # Storage Tab
        storage_tab = QWidget()
        self.tabs.addTab(storage_tab, "Storage")
        # Browser Tab
        browser_tab = QWidget()
        self.tabs.addTab(browser_tab, "Browser")
        # Network Tab
        network_tab = QWidget()
        self.tabs.addTab(network_tab, "Network")
        # Troubleshooting Tab
        trouble_tab = QWidget()
        self.tabs.addTab(trouble_tab, "Troubleshooting")

        # Save/Cancel buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch(1)
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)
