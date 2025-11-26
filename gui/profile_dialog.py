"""
Dialog for creating or editing a profile.

Modern UI version with improved styling and better UX.
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QCheckBox,
    QSpinBox,
    QDoubleSpinBox,
    QComboBox,
    QTextEdit,
    QWidget,
    QVBoxLayout,
    QGroupBox,
    QScrollArea,
    QMessageBox,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QShowEvent

from database.db import Database, Profile
from utils import fingerprint
from gui.animations import AnimationHelper
from gui.styles import (
    TEXT_PRIMARY, TEXT_SECONDARY,
    PRIMARY, BG_DARK, BORDER, CARD_BG,
    get_dialog_stylesheet, style_message_box, create_styled_separator
)
from typing import Dict, Any


class ProfileDialog(QDialog):
    """Dialog window for creating or editing browser profiles."""

    def __init__(self, db: Database, profile: Profile | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("⚙️ Create New Profile" if not profile else "✏️ Edit Profile")
        self.setMinimumWidth(800)
        self.setMinimumHeight(600)
        self.resize(900, 700)  # Set reasonable default size
        self.db = db
        self.profile = profile
        self._animation_played = False  # Track if animation already played
        self._apply_modern_style()
        self._init_ui()
        if profile:
            self._load_profile_data(profile)
        else:
            # Set default values for new profile
            self._set_default_values()
    def showEvent(self, a0: QShowEvent | None) -> None:
        """Override showEvent to add fade-in animation."""
        super().showEvent(a0)
        # Only animate on first show, after content is rendered
        if not self._animation_played and self.isVisible():
            self._animation_played = True
            # Delay animation to ensure content is loaded
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(50, self._play_fade_animation)  # type: ignore
    
    def _play_fade_animation(self):
        """Play fade animation after content is loaded."""
        # Temporarily disable animation to debug interaction issues
        return
        try:
            animation = AnimationHelper.fade_in(self, duration=250, start_opacity=0.0)
            animation.start()
        except Exception as e:
            print(f"Animation error: {e}")
            # Continue without animation if error
    
    def _apply_modern_style(self) -> None:
        """Apply modern styling to the dialog."""
        self.setStyleSheet(get_dialog_stylesheet())
    
    def _style_groupbox(self, groupbox: QGroupBox) -> None:
        """Apply consistent styling to a QGroupBox."""
        groupbox.setStyleSheet(f"""
            QGroupBox {{
                font-size: 12pt;
                font-weight: 600;
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER};
                border-radius: 12px;
                margin-top: 20px;
                padding-top: 24px;
                padding-left: 10px;
                padding-right: 10px;
                padding-bottom: 10px;
                background: {CARD_BG};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                top: 2px;
                padding: 4px 10px;
                background: {BG_DARK};
                color: {PRIMARY};
                border-radius: 6px;
            }}
        """)

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(24, 24, 24, 24)
        
        # ========== Header Section ==========
        header_widget = QWidget(self)
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(4)
        
        title_label = QLabel("Profile Configuration" if not self.profile else "Edit Profile Settings")
        title_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 18pt; font-weight: 700;")
        header_layout.addWidget(title_label)
        
        subtitle_label = QLabel("Configure browser fingerprinting and privacy settings")
        subtitle_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 10pt;")
        subtitle_label.setWordWrap(True)
        header_layout.addWidget(subtitle_label)
        
        main_layout.addWidget(header_widget)
        
        # Add separator line
        separator = create_styled_separator()
        main_layout.addWidget(separator)
        
        # Scrollable content area with proper configuration
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)  # Critical: allows content to resize
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setStyleSheet("")  # Use default styling
        scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # Don't grab focus from children
        
        # Create content widget - this will contain all form elements
        scroll_content = QWidget()
        scroll_content.setObjectName("scrollContent")
        scroll_content.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # Let children handle focus
        
        # Create layout for scroll content
        content_layout = QVBoxLayout(scroll_content)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(10, 10, 10, 10)
        
        # ========== Basic Information Group ==========
        basic_group = QGroupBox("📝 Basic Information")
        self._style_groupbox(basic_group)
        basic_layout = QFormLayout()
        basic_layout.setSpacing(16)
        basic_layout.setContentsMargins(20, 24, 20, 20)
        basic_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        basic_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        
        # Name field
        name_label = QLabel("Profile Name: *")
        name_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.name_edit = QLineEdit(self)
        self.name_edit.setPlaceholderText("Enter a unique name (e.g., Main Account, Work Profile, Test Browser)")
        self.name_edit.setMinimumHeight(36)
        self.name_edit.setToolTip("Required: Give this profile a memorable name")
        self.name_edit.setFocusPolicy(Qt.FocusPolicy.StrongFocus)  # Ensure can receive focus
        self.name_edit.setClearButtonEnabled(True)  # Add clear button
        basic_layout.addRow(name_label, self.name_edit)
        
        # User agent selection
        ua_label = QLabel("User Agent:")
        ua_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        ua_hint = QLabel("   💡 Tip: Random is recommended for maximum anonymity")
        ua_hint.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-style: italic;")
        self.user_agent_combo = QComboBox(self)
        self.user_agent_combo.setMinimumHeight(36)
        self.user_agent_combo.setToolTip("Select browser user agent string (Random = auto-generate unique UA)")
        self.user_agent_combo.addItem("🎲 Random User Agent (Recommended)", userData=None)
        for ua in fingerprint.USER_AGENTS:
            display_ua = ua[:70] + "..." if len(ua) > 70 else ua
            self.user_agent_combo.addItem(display_ua, userData=ua)
        basic_layout.addRow(ua_label, self.user_agent_combo)
        
        # Add UA hint below combo
        basic_layout.addRow("", ua_hint)
        
        # Operating System
        os_label = QLabel("Operating System:")
        os_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.os_combo = QComboBox(self)
        self.os_combo.setMinimumHeight(36)
        self.os_combo.addItem("🪟 Windows 10/11", "Windows")
        self.os_combo.addItem("🍎 macOS (Monterey/Ventura)", "macOS")
        self.os_combo.addItem("🐧 Linux (Ubuntu/Debian)", "Linux")
        self.os_combo.addItem("📱 Android", "Android")
        self.os_combo.addItem("📱 iOS", "iOS")
        self.os_combo.setToolTip("Select operating system to simulate")
        basic_layout.addRow(os_label, self.os_combo)
        
        # Platform & Architecture
        platform_label = QLabel("Platform:")
        platform_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        platform_container = QWidget(self)
        platform_layout = QHBoxLayout(platform_container)
        platform_layout.setContentsMargins(0, 0, 0, 0)
        platform_layout.setSpacing(12)
        
        self.platform_combo = QComboBox(self)
        self.platform_combo.setMinimumHeight(36)
        self.platform_combo.addItem("Win32 (Windows)", "Win32")
        self.platform_combo.addItem("MacIntel (macOS)", "MacIntel")
        self.platform_combo.addItem("Linux x86_64", "Linux x86_64")
        self.platform_combo.addItem("Linux armv7l", "Linux armv7l")
        self.platform_combo.setToolTip("Navigator.platform value")
        
        arch_label = QLabel("   Architecture:")
        arch_label.setStyleSheet(f"color: {TEXT_SECONDARY};")
        self.arch_combo = QComboBox(self)
        self.arch_combo.setMinimumHeight(36)
        self.arch_combo.addItem("x64 (64-bit)", "x64")
        self.arch_combo.addItem("x86 (32-bit)", "x86")
        self.arch_combo.addItem("arm64", "arm64")
        self.arch_combo.setToolTip("CPU architecture")
        
        platform_layout.addWidget(self.platform_combo, 2)
        platform_layout.addWidget(arch_label)
        platform_layout.addWidget(self.arch_combo, 1)
        basic_layout.addRow(platform_label, platform_container)
        
        # Browser Language
        lang_label = QLabel("Languages:")
        lang_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.languages_edit = QLineEdit(self)
        self.languages_edit.setPlaceholderText("e.g., en-US,en;q=0.9,vi;q=0.8")
        self.languages_edit.setMinimumHeight(36)
        self.languages_edit.setToolTip("Browser accept-language header (comma-separated)")
        basic_layout.addRow(lang_label, self.languages_edit)
        
        # Do Not Track
        dnt_label = QLabel("Do Not Track:")
        dnt_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.dnt_combo = QComboBox(self)
        self.dnt_combo.setMinimumHeight(36)
        self.dnt_combo.addItem("🔴 Disabled (Not set)", "0")
        self.dnt_combo.addItem("🟢 Enabled (Send DNT=1)", "1")
        self.dnt_combo.addItem("⚫ Not specified (null)", "null")
        self.dnt_combo.setToolTip("Do Not Track header setting")
        basic_layout.addRow(dnt_label, self.dnt_combo)
        
        basic_group.setLayout(basic_layout)
        content_layout.addWidget(basic_group)
        
        # ========== Display & Hardware Group ==========
        display_group = QGroupBox("🖥️ Display & Hardware Settings")
        self._style_groupbox(display_group)
        display_layout = QFormLayout()
        display_layout.setSpacing(16)
        display_layout.setContentsMargins(20, 24, 20, 20)
        display_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        display_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        
        # Resolution
        res_label = QLabel("Screen Resolution:")
        res_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        res_hint = QLabel("   💡 Common: 1920×1080 (Full HD) | 1366×768 (Laptop) | 2560×1440 (2K)")
        res_hint.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-style: italic;")
        res_container = QWidget(self)
        res_layout = QHBoxLayout(res_container)
        res_layout.setContentsMargins(0, 0, 0, 0)
        res_layout.setSpacing(12)
        
        width_label = QLabel("Width:")
        width_label.setStyleSheet(f"color: {TEXT_SECONDARY};")
        self.width_spin = QSpinBox(res_container)
        self.width_spin.setRange(800, 7680)
        self.width_spin.setValue(1366)
        self.width_spin.setSuffix(" px")
        self.width_spin.setMinimumHeight(36)
        self.width_spin.setMinimumWidth(120)
        self.width_spin.setToolTip("Browser window width in pixels")
        
        times_label = QLabel("×")
        times_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 14pt; font-weight: 700;")
        
        height_label = QLabel("Height:")
        height_label.setStyleSheet(f"color: {TEXT_SECONDARY};")
        self.height_spin = QSpinBox(res_container)
        self.height_spin.setRange(600, 4320)
        self.height_spin.setValue(768)
        self.height_spin.setSuffix(" px")
        self.height_spin.setMinimumHeight(36)
        self.height_spin.setMinimumWidth(120)
        self.height_spin.setToolTip("Browser window height in pixels")
        
        res_layout.addWidget(width_label)
        res_layout.addWidget(self.width_spin)
        res_layout.addWidget(times_label)
        res_layout.addWidget(height_label)
        res_layout.addWidget(self.height_spin)
        res_layout.addStretch()
        
        display_layout.addRow(res_label, res_container)
        display_layout.addRow("", res_hint)
        
        # CPU Cores
        cpu_label = QLabel("CPU Cores:")
        cpu_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        cpu_hint = QLabel("   💡 Recommended: 4-8 cores (matches modern systems)")
        cpu_hint.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-style: italic;")
        self.hc_spin = QSpinBox(self)
        self.hc_spin.setRange(1, 64)
        self.hc_spin.setValue(4)
        self.hc_spin.setMinimumHeight(36)
        self.hc_spin.setMinimumWidth(100)
        self.hc_spin.setToolTip("Number of CPU cores (affects navigator.hardwareConcurrency)")
        display_layout.addRow(cpu_label, self.hc_spin)
        display_layout.addRow("", cpu_hint)
        
        # Device Memory (RAM)
        ram_label = QLabel("Device Memory:")
        ram_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.ram_combo = QComboBox(self)
        self.ram_combo.setMinimumHeight(36)
        self.ram_combo.addItem("2 GB", 2)
        self.ram_combo.addItem("4 GB", 4)
        self.ram_combo.addItem("8 GB (Recommended)", 8)
        self.ram_combo.addItem("16 GB", 16)
        self.ram_combo.addItem("32 GB", 32)
        self.ram_combo.setCurrentIndex(2)  # Default 8GB
        self.ram_combo.setToolTip("Device memory in GB (navigator.deviceMemory)")
        display_layout.addRow(ram_label, self.ram_combo)
        
        # Color Depth
        color_label = QLabel("Color Depth:")
        color_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.color_combo = QComboBox(self)
        self.color_combo.setMinimumHeight(36)
        self.color_combo.addItem("24-bit (True Color)", 24)
        self.color_combo.addItem("32-bit (Deep Color)", 32)
        self.color_combo.addItem("16-bit", 16)
        self.color_combo.setCurrentIndex(0)  # Default 24-bit
        self.color_combo.setToolTip("Screen color depth in bits")
        display_layout.addRow(color_label, self.color_combo)
        
        # Pixel Ratio
        pixel_label = QLabel("Device Pixel Ratio:")
        pixel_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.pixel_combo = QComboBox(self)
        self.pixel_combo.setMinimumHeight(36)
        self.pixel_combo.addItem("1.0 (Standard)", 1.0)
        self.pixel_combo.addItem("1.25", 1.25)
        self.pixel_combo.addItem("1.5 (HD)", 1.5)
        self.pixel_combo.addItem("2.0 (Retina)", 2.0)
        self.pixel_combo.addItem("3.0", 3.0)
        self.pixel_combo.setCurrentIndex(0)  # Default 1.0
        self.pixel_combo.setToolTip("Device pixel ratio (window.devicePixelRatio)")
        display_layout.addRow(pixel_label, self.pixel_combo)
        
        display_group.setLayout(display_layout)
        content_layout.addWidget(display_group)
        
        # ========== Fingerprinting Protection Group ==========
        fingerprint_group = QGroupBox("🔒 Fingerprinting Protection")
        self._style_groupbox(fingerprint_group)
        fingerprint_layout = QFormLayout()
        fingerprint_layout.setSpacing(16)
        fingerprint_layout.setContentsMargins(20, 24, 20, 20)
        fingerprint_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        fingerprint_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        
        # Canvas noise
        canvas_label = QLabel("Canvas Noise:")
        canvas_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.canvas_noise_chk = QCheckBox("✅ Enable canvas fingerprint randomization (Recommended)")
        self.canvas_noise_chk.setToolTip("Adds random noise to canvas rendering to prevent tracking")
        fingerprint_layout.addRow(canvas_label, self.canvas_noise_chk)
        
        # Audio fingerprint
        audio_label = QLabel("Audio Fingerprint:")
        audio_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.audio_fingerprint_chk = QCheckBox("✅ Enable audio context randomization (Recommended)")
        self.audio_fingerprint_chk.setToolTip("Modifies audio context to prevent audio-based tracking")
        fingerprint_layout.addRow(audio_label, self.audio_fingerprint_chk)
        
        # WebRTC (moved here from privacy section)
        webrtc_label = QLabel("WebRTC Protection:")
        webrtc_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.disable_webrtc_chk = QCheckBox("✅ Disable WebRTC to prevent IP leaks (Recommended)")
        self.disable_webrtc_chk.setToolTip("Prevents your real IP from being exposed through WebRTC")
        fingerprint_layout.addRow(webrtc_label, self.disable_webrtc_chk)
        
        # WebGL vendor
        vendor_label = QLabel("WebGL Vendor:")
        vendor_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.webgl_vendor_edit = QLineEdit(self)
        self.webgl_vendor_edit.setPlaceholderText("Auto-filled with default value (e.g., Google Inc. (NVIDIA))")
        self.webgl_vendor_edit.setMinimumHeight(36)
        self.webgl_vendor_edit.setToolTip("WebGL vendor string for GPU fingerprinting")
        fingerprint_layout.addRow(vendor_label, self.webgl_vendor_edit)
        
        # WebGL renderer
        renderer_label = QLabel("WebGL Renderer:")
        renderer_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.webgl_renderer_edit = QLineEdit(self)
        self.webgl_renderer_edit.setPlaceholderText("Auto-filled with default value (e.g., ANGLE (NVIDIA GeForce GTX))")
        self.webgl_renderer_edit.setMinimumHeight(36)
        self.webgl_renderer_edit.setToolTip("WebGL renderer string for GPU fingerprinting")
        fingerprint_layout.addRow(renderer_label, self.webgl_renderer_edit)
        
        # Fonts
        fonts_label = QLabel("Custom Fonts:")
        fonts_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.fonts_edit = QLineEdit(self)
        self.fonts_edit.setPlaceholderText("Auto-filled with common fonts (Arial, Helvetica, etc.)")
        self.fonts_edit.setMinimumHeight(36)
        self.fonts_edit.setToolTip("Comma-separated list of fonts to report as installed")
        fingerprint_layout.addRow(fonts_label, self.fonts_edit)
        
        # Client Rects
        rects_label = QLabel("Client Rects Noise:")
        rects_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.client_rects_chk = QCheckBox("Enable client rects randomization")
        self.client_rects_chk.setToolTip("Adds noise to DOM element measurements")
        fingerprint_layout.addRow(rects_label, self.client_rects_chk)
        
        fingerprint_group.setLayout(fingerprint_layout)
        content_layout.addWidget(fingerprint_group)
        
        # ========== Media Devices Group ==========
        media_group = QGroupBox("🎥 Media Devices (Camera & Microphone)")
        self._style_groupbox(media_group)
        media_layout = QFormLayout()
        media_layout.setSpacing(16)
        media_layout.setContentsMargins(20, 24, 20, 20)
        media_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        media_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        
        # Media Devices Mode
        media_mode_label = QLabel("Media Devices:")
        media_mode_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.media_mode_combo = QComboBox(self)
        self.media_mode_combo.setMinimumHeight(36)
        self.media_mode_combo.addItem("🚫 Block (Deny permission)", "block")
        self.media_mode_combo.addItem("🎭 Fake (Simulate devices)", "fake")
        self.media_mode_combo.addItem("✅ Allow (Use real devices)", "allow")
        self.media_mode_combo.setCurrentIndex(0)  # Default: Block
        self.media_mode_combo.setToolTip("How to handle media device requests")
        media_layout.addRow(media_mode_label, self.media_mode_combo)
        
        # Video Input
        video_label = QLabel("Video Input:")
        video_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.video_combo = QComboBox(self)
        self.video_combo.setMinimumHeight(36)
        self.video_combo.addItem("📹 HD Webcam (1280×720)", "hd")
        self.video_combo.addItem("📹 Full HD Webcam (1920×1080)", "fullhd")
        self.video_combo.addItem("📹 4K Webcam (3840×2160)", "4k")
        self.video_combo.addItem("📹 Generic Camera", "generic")
        self.video_combo.setToolTip("Fake video input device")
        media_layout.addRow(video_label, self.video_combo)
        
        # Audio Input
        audio_input_label = QLabel("Audio Input:")
        audio_input_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.audio_input_combo = QComboBox(self)
        self.audio_input_combo.setMinimumHeight(36)
        self.audio_input_combo.addItem("🎤 Built-in Microphone", "builtin")
        self.audio_input_combo.addItem("🎤 USB Microphone", "usb")
        self.audio_input_combo.addItem("🎤 Headset Microphone", "headset")
        self.audio_input_combo.setToolTip("Fake audio input device")
        media_layout.addRow(audio_input_label, self.audio_input_combo)
        
        # Audio Output
        audio_output_label = QLabel("Audio Output:")
        audio_output_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        self.audio_output_combo = QComboBox(self)
        self.audio_output_combo.setMinimumHeight(36)
        self.audio_output_combo.addItem("🔊 Built-in Speakers", "builtin")
        self.audio_output_combo.addItem("🎧 Headphones", "headphones")
        self.audio_output_combo.addItem("🔊 HDMI Output", "hdmi")
        self.audio_output_combo.setToolTip("Fake audio output device")
        media_layout.addRow(audio_output_label, self.audio_output_combo)
        
        media_group.setLayout(media_layout)
        content_layout.addWidget(media_group)
        
        # ========== Privacy & Network Group ==========
        privacy_group = QGroupBox("🌐 Privacy & Network Settings")
        self._style_groupbox(privacy_group)
        privacy_layout = QFormLayout()
        privacy_layout.setSpacing(16)
        privacy_layout.setContentsMargins(20, 24, 20, 20)
        privacy_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        privacy_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        
        # Proxy Selection
        proxy_label = QLabel("Proxy Server:")
        proxy_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        proxy_hint = QLabel("   💡 Tip: Use Proxy Management tab to add proxies first")
        proxy_hint.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-style: italic;")
        
        # Create proxy selection container with combo box and manual input toggle
        proxy_container = QWidget(self)
        proxy_layout = QVBoxLayout(proxy_container)
        proxy_layout.setContentsMargins(0, 0, 0, 0)
        proxy_layout.setSpacing(8)
        
        # Proxy combo box
        self.proxy_combo = QComboBox(self)
        self.proxy_combo.setMinimumHeight(36)
        self.proxy_combo.setToolTip("Select a proxy from your proxy list (or use manual entry below)")
        
        # Populate proxy combo box
        self.proxy_combo.addItem("🚫 No Proxy (Direct Connection)", None)
        proxies = self.db.get_proxies()
        if proxies:
            for proxy in proxies:
                proxy_display = f"🌐 {proxy['name']} ({proxy['host']}:{proxy['port']}) - {proxy['proxy_type'].upper()}"
                if not proxy.get('is_active', 1):
                    proxy_display = f"⏸️ {proxy['name']} (Inactive)"
                self.proxy_combo.addItem(proxy_display, proxy['id'])
        
        proxy_layout.addWidget(self.proxy_combo)
        
        # Manual proxy input (fallback)
        self.proxy_edit = QLineEdit(self)
        self.proxy_edit.setPlaceholderText("Manual entry (optional): http://IP:PORT or socks5://USER:PASS@IP:PORT")
        self.proxy_edit.setMinimumHeight(36)
        self.proxy_edit.setToolTip("Manual proxy entry - overrides combo box selection above")
        proxy_layout.addWidget(self.proxy_edit)
        
        privacy_layout.addRow(proxy_label, proxy_container)
        privacy_layout.addRow("", proxy_hint)
        
        # Timezone
        tz_label = QLabel("Timezone:")
        tz_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        tz_hint = QLabel("   💡 Default: Asia/Ho_Chi_Minh (GMT+7) - Match with proxy location for best results")
        tz_hint.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-style: italic;")
        self.timezone_edit = QLineEdit(self)
        self.timezone_edit.setPlaceholderText("Auto-filled (e.g., Asia/Ho_Chi_Minh, America/New_York, Europe/London)")
        self.timezone_edit.setMinimumHeight(36)
        self.timezone_edit.setToolTip("IANA timezone identifier - should match your proxy's location")
        privacy_layout.addRow(tz_label, self.timezone_edit)
        privacy_layout.addRow("", tz_hint)
        
        # Geolocation
        geo_label = QLabel("Geolocation:")
        geo_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        geo_hint = QLabel("   💡 Default: Hanoi, Vietnam (21.028511, 105.804817)")
        geo_hint.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-style: italic;")
        latlon_container = QWidget(self)
        latlon_layout = QHBoxLayout(latlon_container)
        latlon_layout.setContentsMargins(0, 0, 0, 0)
        latlon_layout.setSpacing(12)
        
        lat_label = QLabel("Latitude:")
        lat_label.setStyleSheet(f"color: {TEXT_SECONDARY};")
        self.lat_spin = QDoubleSpinBox(self)
        self.lat_spin.setDecimals(6)
        self.lat_spin.setRange(-90.0, 90.0)
        self.lat_spin.setValue(0.0)
        self.lat_spin.setMinimumHeight(36)
        self.lat_spin.setMinimumWidth(150)
        self.lat_spin.setToolTip("GPS latitude coordinate (-90 to 90)")
        
        lon_label = QLabel("Longitude:")
        lon_label.setStyleSheet(f"color: {TEXT_SECONDARY};")
        self.lon_spin = QDoubleSpinBox(self)
        self.lon_spin.setDecimals(6)
        self.lon_spin.setRange(-180.0, 180.0)
        self.lon_spin.setValue(0.0)
        self.lon_spin.setMinimumHeight(36)
        self.lon_spin.setMinimumWidth(150)
        self.lon_spin.setToolTip("GPS longitude coordinate (-180 to 180)")
        
        latlon_layout.addWidget(lat_label)
        latlon_layout.addWidget(self.lat_spin)
        latlon_layout.addSpacing(16)
        latlon_layout.addWidget(lon_label)
        latlon_layout.addWidget(self.lon_spin)
        latlon_layout.addStretch()
        
        privacy_layout.addRow(geo_label, latlon_container)
        privacy_layout.addRow("", geo_hint)
        
        privacy_group.setLayout(privacy_layout)
        content_layout.addWidget(privacy_group)
        
        # ========== Notes Section ==========
        notes_group = QGroupBox("📋 Additional Notes (Optional)")
        self._style_groupbox(notes_group)
        notes_layout = QVBoxLayout()
        notes_layout.setContentsMargins(20, 24, 20, 20)
        notes_layout.setSpacing(8)
        
        notes_hint = QLabel("💡 Add notes about this profile (optional - e.g., purpose, account info, etc.):")
        notes_hint.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt;")
        notes_layout.addWidget(notes_hint)
        
        self.notes_edit = QTextEdit(self)
        self.notes_edit.setPlaceholderText("Examples:\n• Main work profile for Company X\n• Shopping accounts - use with US proxy\n• Test environment - temporary usage only\n• Social media automation profile")
        self.notes_edit.setMinimumHeight(80)
        self.notes_edit.setMaximumHeight(100)
        notes_layout.addWidget(self.notes_edit)
        
        notes_group.setLayout(notes_layout)
        content_layout.addWidget(notes_group)
        
        # Add stretch at end
        content_layout.addStretch()
        
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll, 1)
        
        # Add separator line
        separator2 = create_styled_separator()
        main_layout.addWidget(separator2)
        
        # ========== Action Buttons ==========
        button_container = QWidget(self)
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 16, 0, 0)
        button_layout.setSpacing(12)
        
        # Info label with helpful tips
        info_label = QLabel("💡 All fields are auto-filled with secure defaults | * Required field")
        info_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-style: italic;")
        button_layout.addWidget(info_label)
        button_layout.addStretch()
        
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel, 
            self
        )
        self.button_box.accepted.connect(self.accept)  # type: ignore
        self.button_box.rejected.connect(self.reject)  # type: ignore
        
        # Style buttons with icons
        save_btn = self.button_box.button(QDialogButtonBox.StandardButton.Save)
        if save_btn:  # type: ignore
            save_btn.setText("💾 Save Profile")
            save_btn.setMinimumWidth(140)
            save_btn.setMinimumHeight(40)
        
        cancel_btn = self.button_box.button(QDialogButtonBox.StandardButton.Cancel)
        if cancel_btn:  # type: ignore
            cancel_btn.setText("✖️ Cancel")
            cancel_btn.setMinimumWidth(120)
            cancel_btn.setMinimumHeight(40)
        
        button_layout.addWidget(self.button_box)
        main_layout.addWidget(button_container)

    def _load_profile_data(self, profile: Profile) -> None:
        """Populate form fields with existing profile values."""
        self.name_edit.setText(profile.name)
        # Set user agent selection to matching value if exists; else Random
        index = self.user_agent_combo.findData(profile.user_agent)
        if index >= 0:
            self.user_agent_combo.setCurrentIndex(index)
        else:
            self.user_agent_combo.setCurrentIndex(0)
        self.width_spin.setValue(profile.resolution_width)
        self.height_spin.setValue(profile.resolution_height)
        self.canvas_noise_chk.setChecked(profile.canvas_noise)
        self.webgl_vendor_edit.setText(profile.webgl_vendor or "")
        self.webgl_renderer_edit.setText(profile.webgl_renderer or "")
        self.disable_webrtc_chk.setChecked(profile.disable_webrtc)
        self.fonts_edit.setText(profile.fonts or "")
        self.audio_fingerprint_chk.setChecked(profile.audio_fingerprint)
        self.timezone_edit.setText(profile.timezone or "")
        if profile.latitude is not None:  # type: ignore
            self.lat_spin.setValue(profile.latitude)
        if profile.longitude is not None:  # type: ignore
            self.lon_spin.setValue(profile.longitude)
        if profile.hardware_concurrency is not None:  # type: ignore
            self.hc_spin.setValue(profile.hardware_concurrency)
        
        # Load proxy selection
        if profile.proxy_id:
            # Find and select the proxy by ID
            for i in range(self.proxy_combo.count()):
                if self.proxy_combo.itemData(i) == profile.proxy_id:
                    self.proxy_combo.setCurrentIndex(i)
                    break
        
        # Also load manual proxy text (fallback)
        self.proxy_edit.setText(profile.proxy or "")
        self.notes_edit.setPlainText(profile.notes or "")
        
        # Load advanced settings from metadata JSON
        if hasattr(profile, 'meta') and profile.meta:
            import json
            try:
                metadata = json.loads(profile.meta)
                
                # Load OS
                os_value = metadata.get('os', 'Windows')
                for i in range(self.os_combo.count()):
                    if self.os_combo.itemData(i) == os_value:
                        self.os_combo.setCurrentIndex(i)
                        break
                
                # Load Platform
                platform_value = metadata.get('platform', 'Win32')
                for i in range(self.platform_combo.count()):
                    if self.platform_combo.itemData(i) == platform_value:
                        self.platform_combo.setCurrentIndex(i)
                        break
                
                # Load Architecture
                arch_value = metadata.get('architecture', 'x64')
                for i in range(self.arch_combo.count()):
                    if self.arch_combo.itemData(i) == arch_value:
                        self.arch_combo.setCurrentIndex(i)
                        break
                
                # Load Languages
                languages = metadata.get('languages', 'en-US,en;q=0.9')
                self.languages_edit.setText(languages)
                
                # Load Do Not Track
                dnt_value = metadata.get('do_not_track', '0')
                for i in range(self.dnt_combo.count()):
                    if self.dnt_combo.itemData(i) == dnt_value:
                        self.dnt_combo.setCurrentIndex(i)
                        break
                
                # Load Device Memory
                ram_value = metadata.get('device_memory', 8)
                for i in range(self.ram_combo.count()):
                    if self.ram_combo.itemData(i) == ram_value:
                        self.ram_combo.setCurrentIndex(i)
                        break
                
                # Load Color Depth
                color_value = metadata.get('color_depth', 24)
                for i in range(self.color_combo.count()):
                    if self.color_combo.itemData(i) == color_value:
                        self.color_combo.setCurrentIndex(i)
                        break
                
                # Load Pixel Ratio
                pixel_value = metadata.get('pixel_ratio', 1.0)
                for i in range(self.pixel_combo.count()):
                    if self.pixel_combo.itemData(i) == pixel_value:
                        self.pixel_combo.setCurrentIndex(i)
                        break
                
                # Load Client Rects Noise
                client_rects = metadata.get('client_rects_noise', True)
                self.client_rects_chk.setChecked(client_rects)
                
                # Load Media Devices settings
                media_devices = metadata.get('media_devices', {})
                if media_devices:
                    # Media mode
                    media_mode = media_devices.get('mode', 'block')
                    for i in range(self.media_mode_combo.count()):
                        if self.media_mode_combo.itemData(i) == media_mode:
                            self.media_mode_combo.setCurrentIndex(i)
                            break
                    
                    # Video input
                    video_input = media_devices.get('video_input', 'hd')
                    for i in range(self.video_combo.count()):
                        if self.video_combo.itemData(i) == video_input:
                            self.video_combo.setCurrentIndex(i)
                            break
                    
                    # Audio input
                    audio_input = media_devices.get('audio_input', 'builtin')
                    for i in range(self.audio_input_combo.count()):
                        if self.audio_input_combo.itemData(i) == audio_input:
                            self.audio_input_combo.setCurrentIndex(i)
                            break
                    
                    # Audio output
                    audio_output = media_devices.get('audio_output', 'builtin')
                    for i in range(self.audio_output_combo.count()):
                        if self.audio_output_combo.itemData(i) == audio_output:
                            self.audio_output_combo.setCurrentIndex(i)
                            break
                
            except (json.JSONDecodeError, AttributeError, KeyError) as e:
                print(f"Warning: Could not load metadata: {e}")
                # If metadata is invalid, use defaults (already set by _set_default_values)

    def _set_default_values(self) -> None:
        """Set professional default values for new profile creation."""
        # Set default resolution to most common (1920x1080)
        self.width_spin.setValue(1920)
        self.height_spin.setValue(1080)
        
        # Enable protection features by default for security
        self.canvas_noise_chk.setChecked(True)
        self.audio_fingerprint_chk.setChecked(True)
        self.disable_webrtc_chk.setChecked(True)
        self.client_rects_chk.setChecked(True)
        
        # Set default CPU cores to 8 (modern standard)
        self.hc_spin.setValue(8)
        
        # Set default WebGL values (most common)
        self.webgl_vendor_edit.setText("Google Inc. (NVIDIA)")
        self.webgl_renderer_edit.setText("ANGLE (NVIDIA, NVIDIA GeForce GTX 1650 Direct3D11 vs_5_0 ps_5_0)")
        
        # Set common fonts
        default_fonts = "Arial, Helvetica, Times New Roman, Courier New, Verdana, Georgia, Comic Sans MS, Trebuchet MS, Arial Black, Impact"
        self.fonts_edit.setText(default_fonts)
        
        # Set default timezone to UTC+7 (Asia/Ho_Chi_Minh - Vietnam)
        self.timezone_edit.setText("Asia/Ho_Chi_Minh")
        
        # Set default geolocation to Hanoi, Vietnam
        self.lat_spin.setValue(21.028511)  # Hanoi latitude
        self.lon_spin.setValue(105.804817)  # Hanoi longitude
        
        # Select random user agent by default (index 0)
        self.user_agent_combo.setCurrentIndex(0)
        
        # Set default OS and Platform
        self.os_combo.setCurrentIndex(0)  # Windows
        self.platform_combo.setCurrentIndex(0)  # Win32
        self.arch_combo.setCurrentIndex(0)  # x64
        
        # Set default languages
        self.languages_edit.setText("en-US,en;q=0.9")
        
        # Set DNT to disabled
        self.dnt_combo.setCurrentIndex(0)
        
        # Set default device memory to 8GB
        self.ram_combo.setCurrentIndex(2)
        
        # Set default color depth to 24-bit
        self.color_combo.setCurrentIndex(0)
        
        # Set default pixel ratio to 1.0
        self.pixel_combo.setCurrentIndex(0)
        
        # Set media devices to block by default
        self.media_mode_combo.setCurrentIndex(0)
        self.video_combo.setCurrentIndex(0)
        self.audio_input_combo.setCurrentIndex(0)
        self.audio_output_combo.setCurrentIndex(0)
        
        # No proxy selected by default
        self.proxy_combo.setCurrentIndex(0)
        
        # Clear manual proxy and notes
        self.proxy_edit.clear()
        self.notes_edit.clear()
        
        # Set focus to name field
        self.name_edit.setFocus()

    def accept(self) -> None:
        """Handle the Save action: validate inputs and persist data."""
        # Basic validation
        name = self.name_edit.text().strip()
        if not name:
            # If name is empty, we keep the dialog open
            msg = QMessageBox(self)
            msg.setWindowTitle("Validation Error")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Profile name is required!")
            msg.setInformativeText("Please enter a name for this profile before saving.")
            style_message_box(msg, "warning")
            msg.exec()
            self.name_edit.setFocus()
            return
        
        data = self._gather_data()
        print(f"🔍 ProfileDialog.accept() - Saving profile data: {data}")  # Debug log
        
        try:
            if self.profile:
                # Update existing profile
                print(f"📝 Updating existing profile ID: {self.profile.id}")
                self.db.update_profile(self.profile.id, data)
                print(f"✅ Profile updated successfully")
            else:
                # Insert new profile
                print(f"➕ Adding new profile...")
                new_id = self.db.add_profile(data)
                print(f"✅ New profile created with ID: {new_id}")
        except Exception as e:
            print(f"❌ Error saving profile: {e}")
            import traceback
            traceback.print_exc()
            
            # Show error dialog
            error_msg = QMessageBox(self)
            error_msg.setWindowTitle("Save Error")
            error_msg.setIcon(QMessageBox.Icon.Critical)
            error_msg.setText(f"Failed to save profile: {str(e)}")
            error_msg.setDetailedText(traceback.format_exc())
            style_message_box(error_msg, "error")
            error_msg.exec()
            return  # Don't close dialog on error
        
        super().accept()

    def _gather_data(self) -> Dict[str, Any]:
        """Collect form values into a dictionary for database operations."""
        import json
        
        user_agent = self.user_agent_combo.currentData()
        if not user_agent:
            # Generate random user agent if user left as Random
            user_agent = fingerprint.get_random_user_agent()
        
        # Get selected proxy ID from combo box
        proxy_id = self.proxy_combo.currentData()
        
        # Collect advanced settings into metadata JSON
        metadata: Dict[str, Any] = {
            "os": self.os_combo.currentData(),
            "platform": self.platform_combo.currentData(),
            "architecture": self.arch_combo.currentData(),
            "languages": self.languages_edit.text().strip() or "en-US,en;q=0.9",
            "do_not_track": self.dnt_combo.currentData(),
            "device_memory": self.ram_combo.currentData(),
            "color_depth": self.color_combo.currentData(),
            "pixel_ratio": self.pixel_combo.currentData(),
            "client_rects_noise": self.client_rects_chk.isChecked(),
            "media_devices": {
                "mode": self.media_mode_combo.currentData(),
                "video_input": self.video_combo.currentData(),
                "audio_input": self.audio_input_combo.currentData(),
                "audio_output": self.audio_output_combo.currentData(),
            }
        }
        
        return {
            "name": self.name_edit.text().strip(),
            "user_agent": user_agent,
            "resolution_width": int(self.width_spin.value()),
            "resolution_height": int(self.height_spin.value()),
            "canvas_noise": 1 if self.canvas_noise_chk.isChecked() else 0,
            "webgl_vendor": self.webgl_vendor_edit.text().strip() or None,
            "webgl_renderer": self.webgl_renderer_edit.text().strip() or None,
            "disable_webrtc": 1 if self.disable_webrtc_chk.isChecked() else 0,
            "fonts": self.fonts_edit.text().strip() or None,
            "audio_fingerprint": 1 if self.audio_fingerprint_chk.isChecked() else 0,
            "timezone": self.timezone_edit.text().strip() or None,
            "latitude": float(self.lat_spin.value()),
            "longitude": float(self.lon_spin.value()),
            "hardware_concurrency": int(self.hc_spin.value()),
            "proxy": self.proxy_edit.text().strip() or None,
            "proxy_id": proxy_id,
            "notes": self.notes_edit.toPlainText().strip() or None,
            "meta": json.dumps(metadata),  # Store advanced settings as JSON
        }