from PyQt6.QtWidgets import (
    QDialog, QTabWidget, QWidget, QVBoxLayout, QLabel, QComboBox, QLineEdit,
    QFormLayout, QPushButton, QHBoxLayout, QCheckBox, QRadioButton,
    QFileDialog, QPlainTextEdit
)
from utils.step_logger import StepLogger



class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.resize(720, 500)
        self.setModal(True)
        self.step_logger = StepLogger()

        layout = QVBoxLayout()
        self.tabs = QTabWidget()

        # Add Tabs
        self.tabs.addTab(self._create_general_tab(), "General")
        self.tabs.addTab(self._create_storage_tab(), "Storage")
        self.tabs.addTab(self._create_browser_tab(), "Browser")
        self.tabs.addTab(self._create_network_tab(), "Network")
        self.tabs.addTab(self._create_troubleshooting_tab(), "Troubleshooting")

        layout.addWidget(self.tabs)

        # Bottom Buttons
        bottom = QHBoxLayout()
        self.btn_reset = QPushButton("Reset to default")
        self.btn_reset.setStyleSheet("color: gray;")
        bottom.addWidget(self.btn_reset)
        bottom.addStretch()
        self.btn_save = QPushButton("Save")
        self.btn_save.setFixedWidth(100)
        self.btn_save.setStyleSheet("background-color:#3b82f6;color:white;border-radius:6px;padding:6px;")
        bottom.addWidget(self.btn_save)

        layout.addLayout(bottom)
        self.setLayout(layout)

        # Connect buttons to slots
        self.btn_save.clicked.connect(self.save_settings)
        self.btn_reset.clicked.connect(self.reset_settings)

    def _create_general_tab(self):
        tab = QWidget()
        layout = QFormLayout()

        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["English", "Vietnamese", "Japanese", "Chinese"])
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Light", "Dark", "System Default"])

        layout.addRow(QLabel("Language"), self.lang_combo)
        layout.addRow(QLabel("Theme"), self.theme_combo)
        tab.setLayout(layout)
        return tab

    def save_settings(self):
        from utils.app_settings import AppSettings
        # General
        lang = self.lang_combo.currentText()
        theme = self.theme_combo.currentText()
        try:
            AppSettings.set("language", lang)
            self.step_logger.success("Set language", "set", {"value": lang})
        except Exception as e:
            self.step_logger.fail("Set language", "set", str(e))
            return
        try:
            AppSettings.set("theme", theme)
            self.step_logger.success("Set theme", "set", {"value": theme})
        except Exception as e:
            self.step_logger.fail("Set theme", "set", str(e))
            return
        # Storage
        path = self.path_input.text()
        radio = "use" if self.radio_use.isChecked() else ("copy" if self.radio_copy.isChecked() else "move")
        try:
            AppSettings.set("storage_path", path)
            self.step_logger.success("Set storage_path", "set", {"value": path})
        except Exception as e:
            self.step_logger.fail("Set storage_path", "set", str(e))
            return
        try:
            AppSettings.set("storage_radio", radio)
            self.step_logger.success("Set storage_radio", "set", {"value": radio})
        except Exception as e:
            self.step_logger.fail("Set storage_radio", "set", str(e))
            return
        # Browser
        proxy = bool(self.chk_proxy.isChecked())
        sync = bool(self.chk_sync.isChecked())
        args = self.args_input.text()
        bookmarks = self.bookmarks_input.toPlainText()
        try:
            AppSettings.set("check_proxy", proxy)
            self.step_logger.success("Set check_proxy", "set", {"value": proxy})
        except Exception as e:
            self.step_logger.fail("Set check_proxy", "set", str(e))
            return
        try:
            AppSettings.set("sync_indexeddb", sync)
            self.step_logger.success("Set sync_indexeddb", "set", {"value": sync})
        except Exception as e:
            self.step_logger.fail("Set sync_indexeddb", "set", str(e))
            return
        try:
            AppSettings.set("chrome_args", args)
            self.step_logger.success("Set chrome_args", "set", {"value": args})
        except Exception as e:
            self.step_logger.fail("Set chrome_args", "set", str(e))
            return
        try:
            AppSettings.set("bookmarks", bookmarks)
            self.step_logger.success("Set bookmarks", "set", {"value": bookmarks})
        except Exception as e:
            self.step_logger.fail("Set bookmarks", "set", str(e))
            return
        print("Settings saved!")
        if not self.step_logger.should_continue():
            print(f"STOP: FAIL at step {self.step_logger.last_step().step_name} - {self.step_logger.last_step().reason}")

    def reset_settings(self):
        from utils.app_settings import AppSettings
        defaults = AppSettings.DEFAULTS
        # General
        self.lang_combo.setCurrentText(defaults.get("language", "English"))
        self.theme_combo.setCurrentText(defaults.get("theme", "Light"))

        # Storage
        self.path_input.setText(defaults.get("storage_path", "C:\\Users\\Nam\\.genlogin\\profiles"))
        radio = defaults.get("storage_radio", "use")
        self.radio_use.setChecked(radio == "use")
        self.radio_copy.setChecked(radio == "copy")
        self.radio_move.setChecked(radio == "move")

        # Browser
        self.chk_proxy.setChecked(bool(defaults.get("check_proxy", False)))
        self.chk_sync.setChecked(bool(defaults.get("sync_indexeddb", False)))
        self.args_input.setText(defaults.get("chrome_args", ""))
        self.bookmarks_input.setPlainText(defaults.get("bookmarks", ""))

        print("Settings reset to default!")

    # Storage tab button slots
    def clear_cache(self):
        print("Cache cleared!")

    def delete_old_automation(self):
        print("Old automation deleted!")

    def clean_automation(self):
        print("Automation cleaned!")

    # Troubleshooting tab button slots
    def reinstall_browser(self):
        print("Browser reinstalled!")

    def fix_proxy(self):
        print("Proxy fixed!")

    def reinstall_extensions(self):
        print("Extensions reinstalled!")

    # --------------------------------------------
    # Tab 1: General
    # --------------------------------------------
    # (Removed duplicate _create_general_tab method)

    # --------------------------------------------
    # Tab 2: Storage
    # --------------------------------------------
    def _create_storage_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()

        # Clear cache section
        clear_row = QHBoxLayout()
        clear_row.addWidget(QLabel("Cache (js, css, images, fonts...)"))
        btn_clear_cache = QPushButton("Clear")
        btn_clear_cache.setStyleSheet("color:#dc2626;")
        btn_clear_cache.clicked.connect(self.clear_cache)
        clear_row.addStretch()
        clear_row.addWidget(btn_clear_cache)
        layout.addLayout(clear_row)

        # Delete old automation
        old_row = QHBoxLayout()
        old_row.addWidget(QLabel("Delete automation runs older than 30 days"))
        btn_delete_old = QPushButton("Clear")
        btn_delete_old.setStyleSheet("color:#dc2626;")
        btn_delete_old.clicked.connect(self.delete_old_automation)
        old_row.addStretch()
        old_row.addWidget(btn_delete_old)
        layout.addLayout(old_row)

        # Cleanup
        clean_row = QHBoxLayout()
        clean_row.addWidget(QLabel("Clean up automation"))
        btn_clean = QPushButton("Clear")
        btn_clean.setStyleSheet("color:#dc2626;")
        btn_clean.clicked.connect(self.clean_automation)
        clean_row.addStretch()
        clean_row.addWidget(btn_clean)
        layout.addLayout(clean_row)

        # Storage path
        layout.addWidget(QLabel("Storage location"))
        path_layout = QHBoxLayout()
        self.path_input = QLineEdit("C:\\Users\\Nam\\.genlogin\\profiles")
        btn_browse = QPushButton("📁")
        btn_browse.clicked.connect(self._select_folder)
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(btn_browse)
        layout.addLayout(path_layout)

        # Radio options
        self.radio_use = QRadioButton("Use selected path")
        self.radio_copy = QRadioButton("Copy profiles to selected path")
        self.radio_move = QRadioButton("Move profiles to selected path")
        self.radio_use.setChecked(True)

        layout.addWidget(self.radio_use)
        layout.addWidget(self.radio_copy)
        layout.addWidget(self.radio_move)

        layout.addStretch()
        tab.setLayout(layout)
        return tab

    def _select_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Select Storage Directory")
        if path:
            self.path_input.setText(path)

    # --------------------------------------------
    # Tab 3: Browser
    # --------------------------------------------
    def _create_browser_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()

        self.chk_proxy = QCheckBox("Check proxy before open")
        self.chk_sync = QCheckBox("Sync IndexedDB")
        layout.addWidget(self.chk_proxy)
        layout.addWidget(self.chk_sync)

        layout.addWidget(QLabel("Common chrome arguments"))
        self.args_input = QLineEdit()
        self.args_input.setPlaceholderText("E.g: --disable-gpu;--mute-audio")
        layout.addWidget(self.args_input)

        layout.addWidget(QLabel("Bookmarks (Format: <folder>|<title>|<url>)"))
        self.bookmarks_input = QPlainTextEdit()
        self.bookmarks_input.setPlainText(
            "Facebook|Facebook|https://www.facebook.com/\n"
            "Facebook|Notifications|https://www.facebook.com/settings?tab=notifications\n"
            "Facebook|Account Quality|https://www.facebook.com/accountquality\n"
            "Facebook|Ads Manager|https://www.facebook.com/adsmanager/manage/campaigns\n"
            "Facebook|Billing|https://www.facebook.com/ads/manager/account_settings/account_billing\n"
            "Facebook|Business Manager|https://business.facebook.com/select\n"
            "Dropshipping|Amazon|https://www.amazon.com/\n"
            "Dropshipping|eBay|https://ebay.com/\n"
            "Dropshipping|Walmart|https://walmart.com/\n"
            "Dropshipping|Shopify|https://shopify.com/"
        )
        layout.addWidget(self.bookmarks_input)
        layout.addStretch()
        tab.setLayout(layout)
        return tab

    # --------------------------------------------
    # Tab 4: Network
    # --------------------------------------------
    def _create_network_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Server"))
        server = QComboBox()
        server.addItems(["International - 136ms", "Singapore - 42ms", "US East - 88ms", "Japan - 71ms"])
        server.setEnabled(False)
        layout.addWidget(server)

        layout.addWidget(QLabel("Proxy service checker"))
        tags = [
            "TZ (Suitable for IP v6)", "IPhey (Suitable for IP v6)", "IP Score (Suitable for IP v6)",
            "IP.SB (Suitable for IP v6)", "Lumitest (Suitable for IP v6)", "IPIDEA", "IP Foxy",
            "IP info", "IP api", "IP Geolocation"
        ]
        tag_layout = QHBoxLayout()
        for t in tags:
            btn = QPushButton(t + " ✕")
            btn.setStyleSheet("border:none;background-color:#f1f5f9;border-radius:4px;")
            tag_layout.addWidget(btn)
        layout.addLayout(tag_layout)
        layout.addStretch()
        tab.setLayout(layout)
        return tab

    # --------------------------------------------
    # Tab 5: Troubleshooting
    # --------------------------------------------
    def _create_troubleshooting_tab(self):
        tab = QWidget()
        layout = QFormLayout()

        layout.addRow(QLabel("Reinstall corrupted resources.\nPlease shutdown any running profiles before reinstall."))

        # Browser reinstall section
        row_browser = QHBoxLayout()
        browser_combo = QComboBox()
        browser_combo.addItems(["Titan Browser", "Chrome", "Edge", "Firefox"])
        version_combo = QComboBox()
        version_combo.addItems(["140", "139", "138"])
        btn_reinstall = QPushButton("Reinstall")
        btn_reinstall.setStyleSheet("color:#3b82f6;")
        btn_reinstall.clicked.connect(self.reinstall_browser)
        row_browser.addWidget(browser_combo)
        row_browser.addWidget(version_combo)
        row_browser.addWidget(btn_reinstall)
        layout.addRow(QLabel("Browser / Version"), row_browser)

        # Proxy + extensions
        fix_row = QHBoxLayout()
        btn_fix_proxy = QPushButton("Fix")
        btn_fix_proxy.setStyleSheet("color:#3b82f6;")
        btn_fix_proxy.clicked.connect(self.fix_proxy)
        btn_reinstall_ext = QPushButton("Reinstall")
        btn_reinstall_ext.setStyleSheet("color:#3b82f6;")
        btn_reinstall_ext.clicked.connect(self.reinstall_extensions)
        fix_row.addWidget(btn_fix_proxy)
        fix_row.addWidget(btn_reinstall_ext)
        layout.addRow(QLabel("Proxy tool / Default extensions"), fix_row)

        tab.setLayout(layout)
        return tab