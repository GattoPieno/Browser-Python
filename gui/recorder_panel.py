"""
Recorder Panel - UI for recording browser automation
"""
import json
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QTextEdit, QFileDialog,
    QMessageBox, QGroupBox, QSplitter, QSlider, QSizePolicy
)

from gui.styles import (
    PRIMARY, SECONDARY, SUCCESS, DANGER,
    BG_DARK, BG_MEDIUM, BG_LIGHT, CARD_BG,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER
)


class RecorderPanel(QWidget):
    """Panel for recording browser automation"""
    
    recording_started = pyqtSignal()
    recording_stopped = pyqtSignal()
    recording_saved = pyqtSignal(str)
    playback_started = pyqtSignal(str)
    playback_stopped = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_recording = False
        self.is_paused = False
        self.is_playing = False
        self.actions_count = 0
        self.recording_duration = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_duration)
        
        # 🆕 Real-time recording components
        self.active_driver = None  # Selenium WebDriver (set by parent)
        self.flow_editor = None    # Flow Editor reference (set by parent)
        self.websocket_client = None  # WebSocket connection
        
        # 🆕 Flow Editor Recorder
        self.flow_recorder = None
        self._init_flow_recorder()
        
        self._init_ui()
        self._init_realtime_connection()
    
    def _init_ui(self):
        """Initialize UI components with modern 3-column layout"""
        # Set size policy to expand and shrink properly
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)
        
        # =============== HEADER SECTION ===============
        header_widget = QWidget()
        header_widget.setFixedHeight(70)
        header_widget.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {PRIMARY}, stop:1 {SECONDARY});
                border-radius: 10px;
            }}
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        # Left: Title
        title_section = QVBoxLayout()
        title_section.setSpacing(2)
        
        title_label = QLabel("🎬 Automation Recorder")
        title_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white;")
        title_section.addWidget(title_label)
        
        subtitle_label = QLabel("Record, Save & Replay Browser Actions")
        subtitle_label.setFont(QFont("Segoe UI", 9))
        subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        title_section.addWidget(subtitle_label)
        
        header_layout.addLayout(title_section)
        header_layout.addStretch()
        
        # Right: Status & Stats
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        # Status indicator
        self.status_label = QLabel("⚫ Ready")
        self.status_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.status_label.setStyleSheet(f"color: white; background: rgba(0,0,0,0.3); padding: 8px 16px; border-radius: 6px;")
        stats_layout.addWidget(self.status_label)
        
        # Actions count
        actions_stat = QWidget()
        actions_stat.setStyleSheet("background: rgba(59, 130, 246, 0.3); border-radius: 6px; padding: 8px 12px;")
        actions_stat_layout = QHBoxLayout(actions_stat)
        actions_stat_layout.setContentsMargins(0, 0, 0, 0)
        actions_stat_layout.setSpacing(6)
        
        actions_icon_label = QLabel("🎬")
        actions_icon_label.setFont(QFont("Segoe UI", 12))
        actions_icon_label.setStyleSheet("background: transparent; color: white;")
        actions_stat_layout.addWidget(actions_icon_label)
        
        self.actions_label = QLabel("0")
        self.actions_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.actions_label.setStyleSheet("color: white; background: transparent;")
        actions_stat_layout.addWidget(self.actions_label)
        
        actions_text_label = QLabel("Actions")
        actions_text_label.setFont(QFont("Segoe UI", 8))
        actions_text_label.setStyleSheet("color: rgba(255,255,255,0.7); background: transparent;")
        actions_stat_layout.addWidget(actions_text_label)
        
        stats_layout.addWidget(actions_stat)
        
        # Duration
        duration_stat = QWidget()
        duration_stat.setStyleSheet("background: rgba(16, 185, 129, 0.3); border-radius: 6px; padding: 8px 12px;")
        duration_stat_layout = QHBoxLayout(duration_stat)
        duration_stat_layout.setContentsMargins(0, 0, 0, 0)
        duration_stat_layout.setSpacing(6)
        
        duration_icon_label = QLabel("⏱️")
        duration_icon_label.setFont(QFont("Segoe UI", 12))
        duration_icon_label.setStyleSheet("background: transparent; color: white;")
        duration_stat_layout.addWidget(duration_icon_label)
        
        self.duration_label = QLabel("00:00")
        self.duration_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.duration_label.setStyleSheet("color: white; background: transparent;")
        duration_stat_layout.addWidget(self.duration_label)
        
        stats_layout.addWidget(duration_stat)
        
        header_layout.addLayout(stats_layout)
        
        main_layout.addWidget(header_widget)
        
        # =============== MAIN CONTENT - 3 COLUMNS ===============
        content_splitter = QSplitter(Qt.Orientation.Horizontal)
        content_splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background: {BORDER};
                width: 2px;
            }}
            QSplitter::handle:hover {{
                background: {PRIMARY};
            }}
        """)
        
        # ========== LEFT COLUMN: CONTROLS (25%) ==========
        left_panel = QWidget()
        left_panel.setMinimumWidth(280)
        left_panel.setMaximumWidth(400)
        left_panel_layout = QVBoxLayout(left_panel)
        left_panel_layout.setContentsMargins(0, 0, 0, 0)
        left_panel_layout.setSpacing(10)
        
        # Recording Controls Section
        recording_group = QGroupBox("🎮 Recording Controls")
        recording_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 16px;
                margin-top: 10px;
                font-weight: 600;
                font-size: 10pt;
                color: {TEXT_PRIMARY};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
            }}
        """)
        recording_layout = QVBoxLayout()
        recording_layout.setSpacing(10)
        recording_layout.setContentsMargins(0, 0, 0, 0)
        
        self.start_btn = QPushButton("🔴  START RECORDING")
        self.start_btn.setObjectName("success")
        self.start_btn.clicked.connect(self._on_start_recording)
        self.start_btn.setMinimumHeight(50)
        self.start_btn.setMaximumHeight(50)
        self.start_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {SUCCESS}, stop:1 #10B981);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: 800;
                font-size: 11pt;
                font-family: 'Segoe UI', sans-serif;
                text-align: center;
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #16A34A, stop:1 #059669);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #15803D, stop:1 #047857);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        recording_layout.addWidget(self.start_btn)
        
        self.pause_btn = QPushButton("⏸️  PAUSE")
        self.pause_btn.setObjectName("primary")
        self.pause_btn.clicked.connect(self._on_pause_recording)
        self.pause_btn.setEnabled(False)
        self.pause_btn.setMinimumHeight(50)
        self.pause_btn.setMaximumHeight(50)
        self.pause_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.pause_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pause_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #F59E0B, stop:1 #FBBF24);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: 800;
                font-size: 11pt;
                font-family: 'Segoe UI', sans-serif;
                text-align: center;
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #D97706, stop:1 #F59E0B);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #B45309, stop:1 #D97706);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        recording_layout.addWidget(self.pause_btn)
        
        self.stop_btn = QPushButton("⏹️  STOP RECORDING")
        self.stop_btn.setObjectName("danger")
        self.stop_btn.clicked.connect(self._on_stop_recording)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setMinimumHeight(50)
        self.stop_btn.setMaximumHeight(50)
        self.stop_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {DANGER}, stop:1 #F87171);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: 800;
                font-size: 11pt;
                font-family: 'Segoe UI', sans-serif;
                text-align: center;
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #DC2626, stop:1 #EF4444);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #B91C1C, stop:1 #DC2626);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        recording_layout.addWidget(self.stop_btn)
        
        self.save_file_btn = QPushButton("💾  SAVE TO FILE")
        self.save_file_btn.setObjectName("primary")
        self.save_file_btn.clicked.connect(self._on_save_recording)
        self.save_file_btn.setEnabled(False)
        self.save_file_btn.setMinimumHeight(50)
        self.save_file_btn.setMaximumHeight(50)
        self.save_file_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.save_file_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_file_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0EA5E9, stop:1 #06B6D4);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: 800;
                font-size: 11pt;
                font-family: 'Segoe UI', sans-serif;
                text-align: center;
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0284C7, stop:1 #0891B2);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0369A1, stop:1 #0E7490);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        recording_layout.addWidget(self.save_file_btn)
        
        recording_group.setLayout(recording_layout)
        left_panel_layout.addWidget(recording_group)
        
        # =============== PLAYBACK SECTION ===============
        playback_group = QGroupBox()
        playback_group.setMaximumHeight(130)  # Limit height
        playback_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 12px;
                padding: 20px;
                margin: 0;
            }}
        """)
        
        playback_layout = QVBoxLayout()
        playback_layout.setSpacing(16)
        
        # Playback title
        playback_title = QLabel("▶️ Playback Controls")
        playback_title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        playback_title.setStyleSheet(f"color: {TEXT_PRIMARY}; background: transparent;")
        playback_layout.addWidget(playback_title)
        
        # Speed control with modern slider
        speed_container = QWidget()
        speed_container.setStyleSheet(f"""
            QWidget {{
                background: {BG_DARK};
                border-radius: 10px;
                padding: 16px;
            }}
        """)
        speed_layout = QVBoxLayout(speed_container)
        speed_layout.setSpacing(12)
        
        speed_header = QHBoxLayout()
        speed_label = QLabel("⚡ Playback Speed")
        speed_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        speed_label.setStyleSheet(f"color: {TEXT_PRIMARY}; background: transparent;")
        speed_header.addWidget(speed_label)
        speed_header.addStretch()
        
        self.speed_value_label = QLabel("1.0x")
        self.speed_value_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.speed_value_label.setStyleSheet(f"color: {PRIMARY}; background: transparent;")
        speed_header.addWidget(self.speed_value_label)
        
        speed_layout.addLayout(speed_header)
        
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(10)
        self.speed_slider.setMaximum(300)
        self.speed_slider.setValue(100)
        self.speed_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.speed_slider.setTickInterval(50)
        self.speed_slider.valueChanged.connect(self._on_speed_changed)
        self.speed_slider.setCursor(Qt.CursorShape.PointingHandCursor)
        self.speed_slider.setStyleSheet(f"""
            QSlider::groove:horizontal {{
                border: none;
                height: 10px;
                background: {BG_MEDIUM};
                border-radius: 5px;
            }}
            QSlider::handle:horizontal {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {PRIMARY}, stop:1 {SECONDARY});
                border: 3px solid white;
                width: 22px;
                height: 22px;
                margin: -6px 0;
                border-radius: 11px;
            }}
            QSlider::handle:horizontal:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {SUCCESS}, stop:1 #10B981);
            }}
            QSlider::sub-page:horizontal {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {PRIMARY}, stop:1 {SECONDARY});
                border-radius: 5px;
            }}
        """)
        speed_layout.addWidget(self.speed_slider)
        
        playback_layout.addWidget(speed_container)
        
        # Playback buttons with enhanced styling
        play_btns_layout = QHBoxLayout()
        play_btns_layout.setSpacing(12)
        
        self.play_btn = QPushButton("▶️ Play")
        self.play_btn.setObjectName("success")
        self.play_btn.clicked.connect(self._on_play_recording)
        self.play_btn.setMinimumHeight(48)
        self.play_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.play_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {SUCCESS}, stop:1 #10B981);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: 700;
                font-size: 11pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #16A34A, stop:1 #059669);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #15803D, stop:1 #047857);
            }}
        """)
        play_btns_layout.addWidget(self.play_btn)
        
        self.pause_play_btn = QPushButton("⏸️ Pause")
        self.pause_play_btn.setObjectName("primary")
        self.pause_play_btn.clicked.connect(self._on_pause_playback)
        self.pause_play_btn.setEnabled(False)
        self.pause_play_btn.setMinimumHeight(48)
        self.pause_play_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pause_play_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {PRIMARY}, stop:1 {SECONDARY});
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: 700;
                font-size: 11pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #7C3AED, stop:1 #A855F7);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #6D28D9, stop:1 #9333EA);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        play_btns_layout.addWidget(self.pause_play_btn)
        
        self.stop_play_btn = QPushButton("⏹️ Stop")
        self.stop_play_btn.setObjectName("danger")
        self.stop_play_btn.clicked.connect(self._on_stop_playback)
        self.stop_play_btn.setEnabled(False)
        self.stop_play_btn.setMinimumHeight(48)
        self.stop_play_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_play_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {DANGER}, stop:1 #F87171);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
                font-weight: 700;
                font-size: 11pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #DC2626, stop:1 #EF4444);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #B91C1C, stop:1 #DC2626);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        play_btns_layout.addWidget(self.stop_play_btn)
        
        playback_layout.addLayout(play_btns_layout)
        
        playback_group.setLayout(playback_layout)
        left_panel_layout.addWidget(playback_group)
        
        # Saved Recordings List with modern design
        recordings_group = QGroupBox()
        recordings_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 12px;
                padding: 20px;
                margin: 0;
            }}
        """)
        
        recordings_layout = QVBoxLayout()
        recordings_layout.setSpacing(16)
        
        # Recordings title
        recordings_header = QHBoxLayout()
        recordings_title = QLabel("📂 Saved Recordings Library")
        recordings_title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        recordings_title.setStyleSheet(f"color: {TEXT_PRIMARY}; background: transparent;")
        recordings_header.addWidget(recordings_title)
        recordings_header.addStretch()
        recordings_layout.addLayout(recordings_header)
        
        # Recordings list widget with modern styling
        self.recordings_list = QListWidget()
        self.recordings_list.setMaximumHeight(180)
        self.recordings_list.setStyleSheet(f"""
            QListWidget {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 12px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 10pt;
            }}
            QListWidget::item {{
                padding: 14px;
                border-bottom: 1px solid {BORDER};
                border-radius: 8px;
                margin: 4px 0;
            }}
            QListWidget::item:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {BG_MEDIUM}, stop:1 {BG_LIGHT});
            }}
            QListWidget::item:selected {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {PRIMARY}, stop:1 {SECONDARY});
                color: white;
                border: none;
            }}
        """)
        self.recordings_list.itemDoubleClicked.connect(self._on_recording_double_clicked)
        recordings_layout.addWidget(self.recordings_list)
        
        # Recordings control buttons with modern design
        recordings_btns_layout = QHBoxLayout()
        recordings_btns_layout.setSpacing(8)
        
        refresh_btn = QPushButton("🔄  REFRESH")
        refresh_btn.setObjectName("primary")
        refresh_btn.clicked.connect(self._refresh_recordings_list)
        refresh_btn.setMinimumHeight(45)
        refresh_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER};
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 800;
                font-size: 10pt;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: {PRIMARY};
                color: white;
                border-color: {PRIMARY};
            }}
            QPushButton:pressed {{
                background: {SECONDARY};
            }}
        """)
        recordings_btns_layout.addWidget(refresh_btn)
        
        load_selected_btn = QPushButton("📂  LOAD")
        load_selected_btn.setObjectName("success")
        load_selected_btn.clicked.connect(self._load_selected_recording)
        load_selected_btn.setMinimumHeight(45)
        load_selected_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        load_selected_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        load_selected_btn.setStyleSheet(f"""
            QPushButton {{
                background: {SUCCESS};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 800;
                font-size: 10pt;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: #16A34A;
            }}
            QPushButton:pressed {{
                background: #15803D;
            }}
        """)
        recordings_btns_layout.addWidget(load_selected_btn)
        
        view_selected_btn = QPushButton("👁️  VIEW")
        view_selected_btn.setObjectName("primary")
        view_selected_btn.clicked.connect(self._view_selected_recording)
        view_selected_btn.setMinimumHeight(45)
        view_selected_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        view_selected_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        view_selected_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 800;
                font-size: 10pt;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: {SECONDARY};
            }}
            QPushButton:pressed {{
                background: #6D28D9;
            }}
        """)
        recordings_btns_layout.addWidget(view_selected_btn)
        
        delete_btn = QPushButton("🗑️  DELETE")
        delete_btn.setObjectName("danger")
        delete_btn.clicked.connect(self._delete_selected_recording)
        delete_btn.setMinimumHeight(45)
        delete_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DANGER};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 800;
                font-size: 10pt;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: #DC2626;
            }}
            QPushButton:pressed {{
                background: #B91C1C;
            }}
        """)
        recordings_btns_layout.addWidget(delete_btn)
        
        recordings_layout.addLayout(recordings_btns_layout)
        
        recordings_group.setLayout(recordings_layout)
        left_panel_layout.addWidget(recordings_group)
        
        # Last Saved Recording Profile - NEW
        last_saved_group = QGroupBox("📋 Last Saved Recording")
        last_saved_group.setStyleSheet(f"""
            QGroupBox {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {CARD_BG}, stop:1 {BG_MEDIUM});
                border: 2px solid {PRIMARY};
                border-radius: 12px;
                padding: 20px;
                margin-top: 12px;
                font-weight: 700;
                font-size: 11pt;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 12px;
                color: {PRIMARY};
            }}
        """)
        
        last_saved_layout = QVBoxLayout()
        last_saved_layout.setSpacing(12)
        
        # Create info cards container
        info_cards = QWidget()
        info_cards_layout = QVBoxLayout(info_cards)
        info_cards_layout.setContentsMargins(0, 0, 0, 0)
        info_cards_layout.setSpacing(10)
        
        # Filename card
        filename_card = QWidget()
        filename_card.setStyleSheet(f"""
            QWidget {{
                background: {BG_DARK};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 12px;
            }}
        """)
        filename_layout = QHBoxLayout(filename_card)
        filename_layout.setContentsMargins(12, 8, 12, 8)
        
        filename_icon = QLabel("📄")
        filename_icon.setFont(QFont("Segoe UI Emoji", 16))
        filename_layout.addWidget(filename_icon)
        
        filename_content = QVBoxLayout()
        filename_label_text = QLabel("Filename:")
        filename_label_text.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-weight: 500;")
        self.last_saved_filename = QLabel("No file saved yet")
        self.last_saved_filename.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 10pt; font-weight: 600;")
        self.last_saved_filename.setWordWrap(True)
        filename_content.addWidget(filename_label_text)
        filename_content.addWidget(self.last_saved_filename)
        filename_layout.addLayout(filename_content, 1)
        
        info_cards_layout.addWidget(filename_card)
        
        # Stats cards row
        stats_row = QWidget()
        stats_layout = QHBoxLayout(stats_row)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(10)
        
        # Actions count card
        actions_card = QWidget()
        actions_card.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3B82F6, stop:1 #2563EB);
                border-radius: 8px;
                padding: 12px;
            }}
        """)
        actions_card_layout = QVBoxLayout(actions_card)
        actions_card_layout.setContentsMargins(12, 10, 12, 10)
        actions_card_layout.setSpacing(4)
        
        actions_icon_label = QLabel("📊")
        actions_icon_label.setFont(QFont("Segoe UI Emoji", 14))
        actions_icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        actions_card_layout.addWidget(actions_icon_label)
        
        self.last_saved_actions = QLabel("0")
        self.last_saved_actions.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self.last_saved_actions.setStyleSheet("color: white;")
        self.last_saved_actions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        actions_card_layout.addWidget(self.last_saved_actions)
        
        actions_text = QLabel("Actions")
        actions_text.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 8pt;")
        actions_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        actions_card_layout.addWidget(actions_text)
        
        stats_layout.addWidget(actions_card)
        
        # Duration card
        duration_card = QWidget()
        duration_card.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #22C55E, stop:1 #16A34A);
                border-radius: 8px;
                padding: 12px;
            }}
        """)
        duration_card_layout = QVBoxLayout(duration_card)
        duration_card_layout.setContentsMargins(12, 10, 12, 10)
        duration_card_layout.setSpacing(4)
        
        duration_icon_label = QLabel("⏱️")
        duration_icon_label.setFont(QFont("Segoe UI Emoji", 14))
        duration_icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        duration_card_layout.addWidget(duration_icon_label)
        
        self.last_saved_duration = QLabel("00:00")
        self.last_saved_duration.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.last_saved_duration.setStyleSheet("color: white;")
        self.last_saved_duration.setAlignment(Qt.AlignmentFlag.AlignCenter)
        duration_card_layout.addWidget(self.last_saved_duration)
        
        duration_text = QLabel("Duration")
        duration_text.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 8pt;")
        duration_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        duration_card_layout.addWidget(duration_text)
        
        stats_layout.addWidget(duration_card)
        
        # File size card
        size_card = QWidget()
        size_card.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8B5CF6, stop:1 #7C3AED);
                border-radius: 8px;
                padding: 12px;
            }}
        """)
        size_card_layout = QVBoxLayout(size_card)
        size_card_layout.setContentsMargins(12, 10, 12, 10)
        size_card_layout.setSpacing(4)
        
        size_icon_label = QLabel("💾")
        size_icon_label.setFont(QFont("Segoe UI Emoji", 14))
        size_icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        size_card_layout.addWidget(size_icon_label)
        
        self.last_saved_size = QLabel("0 KB")
        self.last_saved_size.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.last_saved_size.setStyleSheet("color: white;")
        self.last_saved_size.setAlignment(Qt.AlignmentFlag.AlignCenter)
        size_card_layout.addWidget(self.last_saved_size)
        
        size_text = QLabel("File Size")
        size_text.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 8pt;")
        size_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        size_card_layout.addWidget(size_text)
        
        stats_layout.addWidget(size_card)
        
        info_cards_layout.addWidget(stats_row)
        
        # Timestamp card
        timestamp_card = QWidget()
        timestamp_card.setStyleSheet(f"""
            QWidget {{
                background: {BG_DARK};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 12px;
            }}
        """)
        timestamp_layout = QHBoxLayout(timestamp_card)
        timestamp_layout.setContentsMargins(12, 8, 12, 8)
        
        timestamp_icon = QLabel("🕐")
        timestamp_icon.setFont(QFont("Segoe UI Emoji", 16))
        timestamp_layout.addWidget(timestamp_icon)
        
        timestamp_content = QVBoxLayout()
        timestamp_label_text = QLabel("Saved at:")
        timestamp_label_text.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 9pt; font-weight: 500;")
        self.last_saved_timestamp = QLabel("--")
        self.last_saved_timestamp.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 10pt; font-weight: 600;")
        timestamp_content.addWidget(timestamp_label_text)
        timestamp_content.addWidget(self.last_saved_timestamp)
        timestamp_layout.addLayout(timestamp_content, 1)
        
        info_cards_layout.addWidget(timestamp_card)
        
        # Quick action buttons
        quick_btns_layout = QHBoxLayout()
        quick_btns_layout.setSpacing(8)
        
        open_folder_btn = QPushButton("📁  OPEN FOLDER")
        open_folder_btn.setMinimumHeight(42)
        open_folder_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        open_folder_btn.clicked.connect(self._open_recordings_folder)
        open_folder_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        open_folder_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 800;
                font-size: 10pt;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: {SECONDARY};
            }}
        """)
        quick_btns_layout.addWidget(open_folder_btn)
        
        reload_btn = QPushButton("🔄  RELOAD")
        reload_btn.setMinimumHeight(42)
        reload_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        reload_btn.clicked.connect(lambda: self._load_last_saved_file())
        reload_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        reload_btn.setStyleSheet(f"""
            QPushButton {{
                background: {SUCCESS};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 800;
                font-size: 10pt;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: #16A34A;
            }}
        """)
        quick_btns_layout.addWidget(reload_btn)
        
        info_cards_layout.addLayout(quick_btns_layout)
        
        last_saved_layout.addWidget(info_cards)
        last_saved_group.setLayout(last_saved_layout)
        left_panel_layout.addWidget(last_saved_group)
        
        # Add stretch to push all controls to top
        left_panel_layout.addStretch()
        
        # Add left panel to splitter
        content_splitter.addWidget(left_panel)
        
        # ========== RIGHT COLUMN: ACTIONS & DETAILS (75%) ==========
        right_panel = QWidget()
        right_panel_layout = QVBoxLayout(right_panel)
        right_panel_layout.setContentsMargins(8, 0, 0, 0)
        right_panel_layout.setSpacing(12)
        
        # Load recordings list on startup
        self._refresh_recordings_list()
        
        # Splitter for actions list and details
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Actions list
        actions_group = QGroupBox("Recorded Actions")
        actions_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 16px;
                margin-top: 10px;
                font-weight: 600;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
                color: {TEXT_PRIMARY};
            }}
        """)
        
        actions_layout = QVBoxLayout()
        
        self.actions_list = QListWidget()
        self.actions_list.setStyleSheet(f"""
            QListWidget {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 8px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 9pt;
            }}
            QListWidget::item {{
                padding: 8px;
                border-bottom: 1px solid {BORDER};
            }}
            QListWidget::item:hover {{
                background: {BG_MEDIUM};
            }}
            QListWidget::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
        """)
        actions_layout.addWidget(self.actions_list)
        
        actions_group.setLayout(actions_layout)
        splitter.addWidget(actions_group)
        
        # Action details
        details_group = QGroupBox("Action Details")
        details_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 16px;
                margin-top: 10px;
                font-weight: 600;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
                color: {TEXT_PRIMARY};
            }}
        """)
        

        details_group = QGroupBox("Action Details")
        details_layout = QVBoxLayout()
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 12px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 9pt;
            }}
        """)
        self.details_text.setPlaceholderText("Select an action to view details...")
        details_layout.addWidget(self.details_text)
        
        details_group.setLayout(details_layout)
        splitter.addWidget(details_group)
        
        right_panel_layout.addWidget(splitter, 1)
        
        # Action buttons at bottom with premium styling - 2 rows for better responsiveness
        action_btns_container = QVBoxLayout()
        action_btns_container.setSpacing(8)
        
        # Row 1: Main action buttons
        action_btns_row1 = QHBoxLayout()
        action_btns_row1.setSpacing(8)
        
        self.save_btn = QPushButton("💾 Save")
        self.save_btn.setObjectName("success")
        self.save_btn.clicked.connect(self._on_save_recording)
        self.save_btn.setMinimumHeight(44)
        self.save_btn.setMaximumHeight(44)
        self.save_btn.setEnabled(False)  # Initially disabled
        self.save_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {SUCCESS}, stop:1 #10B981);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 700;
                font-size: 9pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #16A34A, stop:1 #059669);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #15803D, stop:1 #047857);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        action_btns_row1.addWidget(self.save_btn)
        
        # Convert to Flow button
        self.convert_to_flow_btn = QPushButton("🎨 Flow")
        self.convert_to_flow_btn.setObjectName("primary")
        self.convert_to_flow_btn.clicked.connect(self._on_convert_to_flow)
        self.convert_to_flow_btn.setMinimumHeight(44)
        self.convert_to_flow_btn.setMaximumHeight(44)
        self.convert_to_flow_btn.setEnabled(False)  # Initially disabled
        self.convert_to_flow_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #F59E0B, stop:1 #F97316);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 700;
                font-size: 9pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #D97706, stop:1 #EA580C);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #B45309, stop:1 #C2410C);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        action_btns_row1.addWidget(self.convert_to_flow_btn)
        
        self.load_btn = QPushButton("📂 Load")
        self.load_btn.setObjectName("primary")
        self.load_btn.clicked.connect(self._on_load_recording)
        self.load_btn.setMinimumHeight(44)
        self.load_btn.setMaximumHeight(44)
        self.load_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {PRIMARY}, stop:1 {SECONDARY});
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 700;
                font-size: 9pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #7C3AED, stop:1 #A855F7);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #6D28D9, stop:1 #9333EA);
            }}
        """)
        action_btns_row1.addWidget(self.load_btn)
        
        self.view_btn = QPushButton("👁️ View")
        self.view_btn.setObjectName("primary")
        self.view_btn.clicked.connect(self._on_view_recording)
        self.view_btn.setMinimumHeight(44)
        self.view_btn.setMaximumHeight(44)
        self.view_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0EA5E9, stop:1 #06B6D4);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 700;
                font-size: 9pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0284C7, stop:1 #0891B2);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #0369A1, stop:1 #0E7490);
            }}
        """)
        action_btns_row1.addWidget(self.view_btn)
        
        self.clear_btn = QPushButton("🗑️ Clear")
        self.clear_btn.setObjectName("danger")
        self.clear_btn.clicked.connect(self._on_clear_recording)
        self.clear_btn.setMinimumHeight(44)
        self.clear_btn.setMaximumHeight(44)
        self.clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {DANGER}, stop:1 #F87171);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 700;
                font-size: 9pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #DC2626, stop:1 #EF4444);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #B91C1C, stop:1 #DC2626);
            }}
        """)
        action_btns_row1.addWidget(self.clear_btn)
        
        action_btns_container.addLayout(action_btns_row1)
        
        # Row 2: Demo button (full width for prominence)
        action_btns_row2 = QHBoxLayout()
        action_btns_row2.setSpacing(8)
        
        self.demo_flow_btn = QPushButton("🎬 Demo Real-Time Flow Generation")
        self.demo_flow_btn.setObjectName("primary")
        self.demo_flow_btn.clicked.connect(self._demo_realtime_flow)
        self.demo_flow_btn.setMinimumHeight(44)
        self.demo_flow_btn.setMaximumHeight(44)
        self.demo_flow_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #8B5CF6, stop:1 #A855F7);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 700;
                font-size: 9pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #7C3AED, stop:1 #9333EA);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #6D28D9, stop:1 #7E22CE);
            }}
        """)
        action_btns_row2.addWidget(self.demo_flow_btn)
        
        action_btns_container.addLayout(action_btns_row2)
        
        right_panel_layout.addLayout(action_btns_container)
        
        # Add right panel to splitter
        content_splitter.addWidget(right_panel)
        
        # Set initial splitter sizes (30% left, 70% right)
        content_splitter.setSizes([300, 700])
        
        # Add content splitter to main layout
        main_layout.addWidget(content_splitter)
        
        # Connect signals
        self.actions_list.itemClicked.connect(self._on_action_selected)
    
    def _on_start_recording(self):
        """Handle start recording button click - can start before browser launch"""
        self.is_recording = True
        self.is_paused = False
        self.actions_count = 0
        self.recording_duration = 0
        
        self.status_label.setText("🔴 Recording...")
        self.status_label.setStyleSheet(f"color: {DANGER}; font-weight: bold;")
        
        self.start_btn.setEnabled(False)
        self.pause_btn.setEnabled(True)
        self.stop_btn.setEnabled(True)
        self.save_file_btn.setEnabled(False)  # Disable save while recording
        self.save_btn.setEnabled(False)  # Disable bottom save button too
        
        # Clear previous actions
        self.actions_list.clear()
        
        self.timer.start(1000)  # Update every second
        
        self.recording_started.emit()
        
        # 🆕 Start Flow Editor Recording
        self._start_flow_recording()
        
        # 🆕 Try to inject script if browser already exists
        # If no browser yet, injection will happen automatically when browser launches
        self._try_inject_if_browser_exists()
    
    def _on_pause_recording(self):
        """Handle pause/resume recording button click"""
        if self.is_paused:
            # Resume
            self.is_paused = False
            self.pause_btn.setText("⏸️ Pause")
            self.status_label.setText("🔴 Recording...")
            self.status_label.setStyleSheet(f"color: {DANGER}; font-weight: bold;")
            self.timer.start(1000)
        else:
            # Pause
            self.is_paused = True
            self.pause_btn.setText("▶️ Resume")
            self.status_label.setText("⏸️ Paused")
            self.status_label.setStyleSheet(f"color: {PRIMARY}; font-weight: bold;")
            self.timer.stop()
    
    def _on_stop_recording(self):
        """Handle stop recording button click"""
        self.is_recording = False
        self.is_paused = False
        self.timer.stop()
        
        self.status_label.setText("⏹️ Recording Stopped")
        self.status_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-weight: bold;")
        
        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.pause_btn.setText("⏸️ Pause")
        self.stop_btn.setEnabled(False)
        
        # Debug: Print actions count
        print(f"🔍 DEBUG: Stop recording called - actions_count = {self.actions_count}")
        
        # ALWAYS enable save buttons, but show warning if no actions
        self.save_file_btn.setEnabled(True)
        self.save_btn.setEnabled(True)
        self.convert_to_flow_btn.setEnabled(True if self.actions_count > 0 else False)
        print(f"✅ DEBUG: Save buttons ENABLED (actions_count = {self.actions_count})")
        
        self.recording_stopped.emit()
        
        # 🆕 Stop Flow Editor Recording
        self._stop_flow_recording()
        
        if self.actions_count > 0:
            # Show success message with actions
            QMessageBox.information(self, "Recording Stopped", 
                                  f"✅ Recording stopped successfully!\n\n"
                                  f"📊 {self.actions_count} actions recorded\n"
                                  f"⏱️ Duration: {self.recording_duration} seconds\n\n"
                                  f"💾 You can now save your recording!")
        else:
            # Show warning but still allow save (will save empty or test recording)
            QMessageBox.warning(self, "No Actions Recorded", 
                "⚠️ No browser actions were recorded!\n\n"
                "This usually means:\n"
                "• You didn't launch a browser profile, OR\n"
                "• You didn't perform any actions in the browser\n\n"
                "💡 What you can do:\n"
                "1️⃣ Click 'Start Recording' again and:\n"
                "   - Go to 'Browser Profiles' tab\n"
                "   - Launch a profile\n"
                "   - Perform actions (click, type, navigate)\n"
                "   - Come back and click 'Stop'\n\n"
                "2️⃣ OR click '🧪 Add Test Action' button\n"
                "   to add sample actions for testing\n\n"
                "3️⃣ OR click 'Load Recording' to load\n"
                "   an existing recording\n\n"
                "✅ Save buttons are now enabled if you want\n"
                "to save an empty recording.",
                QMessageBox.StandardButton.Ok)
    
    def _update_duration(self):
        """Update recording duration"""
        self.recording_duration += 1
        minutes = self.recording_duration // 60
        seconds = self.recording_duration % 60
        self.duration_label.setText(f"{minutes:02d}:{seconds:02d}")
    
    def add_action(self, action_text: str, action_data: dict | None = None):
        """Add an action to the list"""
        self.actions_count += 1
        self.actions_label.setText(f"{self.actions_count}")  # Just the number for the card
        
        item = QListWidgetItem(f"[{self.actions_count}] {action_text}")
        if action_data:
            item.setData(Qt.ItemDataRole.UserRole, action_data)
        self.actions_list.addItem(item)
        self.actions_list.scrollToBottom()
    
    def _on_action_selected(self, item: QListWidgetItem):
        """Handle action item selection"""
        action_data = item.data(Qt.ItemDataRole.UserRole)
        if action_data:
            details = f"Action Details:\n\n"
            for key, value in action_data.items():
                details += f"{key}: {value}\n"
            self.details_text.setText(details)
    
    def _on_save_recording(self):
        """Handle save recording button click - Auto-save to examples/recordings folder"""
        print(f"🔍 DEBUG: Save button clicked - actions_count = {self.actions_count}")
        
        # REMOVED: No longer blocking save when actions_count == 0
        # Users can save empty recordings or test recordings
        
        # Auto-generate filename with timestamp
        from pathlib import Path
        
        # Get the project root directory
        project_root = Path(__file__).resolve().parent.parent
        recordings_dir = project_root / "examples" / "recordings"
        
        # Create directory if it doesn't exist
        recordings_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 DEBUG: Recordings directory = {recordings_dir}")
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = recordings_dir / f"recording_{timestamp}.json"
        
        print(f"💾 DEBUG: Saving to filename = {filename}")
        
        # Collect all actions from the list
        actions_data = []
        for i in range(self.actions_list.count()):
            item = self.actions_list.item(i)
            action_data = item.data(Qt.ItemDataRole.UserRole)
            if action_data:
                actions_data.append(action_data)
            else:
                # If no data, at least save the text
                actions_data.append({
                    "action": "custom",
                    "description": item.text()
                })
        
        print(f"📊 DEBUG: Collected {len(actions_data)} actions")
        
        # Create recording object
        recording = {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "actions_count": self.actions_count,
            "duration": self.recording_duration,
            "actions": actions_data
        }
        
        # Save to file
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(recording, f, indent=2, ensure_ascii=False)
            
            print(f"✅ DEBUG: File saved successfully!")
            
            self.recording_saved.emit(str(filename))
            
            # Refresh recordings list FIRST before showing message
            self._refresh_recordings_list()
            
            # Update the last saved profile panel
            self._update_last_saved_profile(filename)
            
            # Show success message
            from pathlib import Path
            filename_short = Path(filename).name
            
            if self.actions_count > 0:
                QMessageBox.information(self, "Saved Successfully! ✅", 
                    f"Recording automatically saved to:\n📄 {filename_short}\n\n"
                    f"📊 Details:\n"
                    f"  • {self.actions_count} actions recorded\n"
                    f"  • Duration: {self.recording_duration} seconds\n\n"
                    f"✅ File appeared in 'Saved Recordings' list!\n"
                    f"👇 Check 'Last Saved Recording' panel below for details.")
            else:
                QMessageBox.information(self, "Empty Recording Saved ✅", 
                    f"Empty recording saved to:\n📄 {filename_short}\n\n"
                    f"⚠️ Note: This recording has 0 actions.\n"
                    f"  • Duration: {self.recording_duration} seconds\n\n"
                    f"💡 To record actions:\n"
                    f"  1. Start Recording\n"
                    f"  2. Launch a browser profile\n"
                    f"  3. Perform actions in the browser\n"
                    f"  4. Stop and Save\n\n"
                    f"👇 Check 'Last Saved Recording' panel below for details.")
        except Exception as e:
            print(f"❌ DEBUG: Error saving file - {str(e)}")
            QMessageBox.critical(self, "Error", f"Failed to save recording:\n{str(e)}")
    
    def _on_convert_to_flow(self):
        """Handle convert to flow button click - Auto-convert current recording to visual flow"""
        print(f"🎨 DEBUG: Convert to Flow button clicked")
        
        if self.actions_count == 0:
            QMessageBox.warning(self, "No Actions", 
                "Cannot convert empty recording to flow.\n\n"
                "Please record some actions first:\n"
                "1. Click 'Start Recording'\n"
                "2. Launch a browser profile\n"
                "3. Perform actions in the browser\n"
                "4. Click 'Stop Recording'\n"
                "5. Then convert to flow")
            return
        
        # First, save the recording if not already saved
        if not hasattr(self, 'last_saved_file') or not self.last_saved_file:
            # Auto-save first
            from pathlib import Path
            project_root = Path(__file__).resolve().parent.parent
            recordings_dir = project_root / "examples" / "recordings"
            recordings_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = recordings_dir / f"recording_{timestamp}.json"
            
            # Collect actions
            actions_data = []
            for i in range(self.actions_list.count()):
                item = self.actions_list.item(i)
                action_data = item.data(Qt.ItemDataRole.UserRole)
                if action_data:
                    actions_data.append(action_data)
                else:
                    actions_data.append({
                        "action": "custom",
                        "description": item.text()
                    })
            
            # Create recording
            recording = {
                "version": "1.0",
                "created_at": datetime.now().isoformat(),
                "actions_count": self.actions_count,
                "duration": self.recording_duration,
                "actions": actions_data
            }
            
            # Save
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(recording, f, indent=2, ensure_ascii=False)
                self.last_saved_file = str(filename)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save recording:\n{str(e)}")
                return
        
        # Ask user if they want to convert
        reply = QMessageBox.question(
            self,
            "🎨 Convert to Visual Flow",
            f"Convert this recording to a visual flow?\n\n"
            f"📊 Recording Info:\n"
            f"  • {self.actions_count} actions\n"
            f"  • Duration: {self.recording_duration} seconds\n\n"
            f"This will:\n"
            f"✨ Analyze your recorded actions\n"
            f"🎯 Create optimized flow nodes\n"
            f"🔗 Connect them intelligently\n"
            f"📊 Display on Flow Editor canvas\n\n"
            f"Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Call conversion (will be handled by integration class)
            self._convert_recording_to_flow(self.last_saved_file)
    
    def _convert_recording_to_flow(self, recording_file: str):
        """Internal method to convert recording to flow - to be connected by integration"""
        # This will be overridden by the integration class
        # For now, just show a message
        QMessageBox.information(self, "Feature Ready", 
            "Flow conversion feature is ready!\n\n"
            f"Recording file: {recording_file}\n\n"
            "This will be connected to the Flow Editor automatically.")
    
    def _on_load_recording(self):
        """Handle load recording button click"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Load Recording", "", "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            try:
                import json
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Clear current actions
                self.actions_list.clear()
                self.actions_count = 0
                
                # Load actions
                actions = data.get('actions', [])
                for action in actions:
                    action_type = action.get('action_type', 'unknown')
                    selector = action.get('selector', '')
                    value = action.get('value', '')
                    url = action.get('url', '')
                    
                    if url:
                        action_text = f"{action_type}: {url}"
                    elif selector and value:
                        action_text = f"{action_type}: {selector} = {value}"
                    elif selector:
                        action_text = f"{action_type}: {selector}"
                    else:
                        action_text = f"{action_type}"
                    
                    self.add_action(action_text, action)
                
                # Enable save buttons if we loaded actions
                if self.actions_count > 0:
                    self.save_file_btn.setEnabled(True)
                    self.save_btn.setEnabled(True)
                    self.convert_to_flow_btn.setEnabled(True)
                
                QMessageBox.information(self, "Loaded", 
                    f"Recording loaded from:\n{filename}\n\n{len(actions)} actions loaded.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load recording:\n{str(e)}")
    
    def _on_speed_changed(self, value: int):
        """Handle speed slider change"""
        speed = value / 100.0
        self.speed_value_label.setText(f"{speed:.1f}x")
    
    def _on_view_recording(self):
        """Handle view recording file button click"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Recording File to View", "", "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                    data = json.loads(content)
                
                # Format the content for display
                view_text = "=" * 60 + "\n"
                view_text += f"📄 RECORDING FILE: {filename}\n"
                view_text += "=" * 60 + "\n\n"
                
                # Show metadata
                view_text += "📊 METADATA:\n"
                view_text += f"  • Version: {data.get('version', 'N/A')}\n"
                view_text += f"  • Created: {data.get('created_at', 'N/A')}\n"
                view_text += f"  • Actions Count: {data.get('actions_count', len(data.get('actions', [])))}\n"
                view_text += f"  • Duration: {data.get('duration', 0)} seconds\n\n"
                
                # Show actions
                actions = data.get('actions', [])
                view_text += f"🎬 ACTIONS ({len(actions)}):\n"
                view_text += "-" * 60 + "\n"
                
                for idx, action in enumerate(actions, 1):
                    view_text += f"\n[{idx}] "
                    action_type = action.get('action_type', action.get('action', 'unknown'))
                    view_text += f"Type: {action_type}\n"
                    
                    if 'url' in action and action['url']:
                        view_text += f"    URL: {action['url']}\n"
                    if 'selector' in action and action['selector']:
                        view_text += f"    Selector: {action['selector']}\n"
                    if 'value' in action and action['value']:
                        view_text += f"    Value: {action['value']}\n"
                    if 'x' in action and 'y' in action:
                        view_text += f"    Position: ({action['x']}, {action['y']})\n"
                    if 'timestamp' in action:
                        view_text += f"    Timestamp: {action['timestamp']}\n"
                
                view_text += "\n" + "=" * 60 + "\n"
                view_text += "📝 RAW JSON:\n"
                view_text += "=" * 60 + "\n"
                view_text += json.dumps(data, indent=2, ensure_ascii=False)
                
                # Display in details text area
                self.details_text.setText(view_text)
                
                QMessageBox.information(self, "File Viewed", 
                    f"Recording file loaded for viewing:\n{filename}\n\n{len(actions)} actions found.")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to view recording file:\n{str(e)}")
    
    def _on_play_recording(self):
        """Handle play recording button click"""
        if self.actions_count == 0:
            QMessageBox.warning(self, "No Actions", "No actions to play. Load or record actions first.")
            return
        
        # Get loaded file path or prompt user
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Recording to Play", "", "JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            self.is_playing = True
            self.play_btn.setEnabled(False)
            self.pause_play_btn.setEnabled(True)
            self.stop_play_btn.setEnabled(True)
            
            # Emit signal with filepath
            self.playback_started.emit(filename)
            
            QMessageBox.information(self, "Playback Started", 
                "Playback started! Make sure you have launched a browser profile first.")
    
    def _on_pause_playback(self):
        """Handle pause playback button click"""
        # This will be handled by the main window
        self.pause_play_btn.setText("▶️ Resume" if self.is_playing else "⏸️ Pause")
        self.is_playing = not self.is_playing
    
    def _on_stop_playback(self):
        """Handle stop playback button click"""
        self.is_playing = False
        self.play_btn.setEnabled(True)
        self.pause_play_btn.setEnabled(False)
        self.stop_play_btn.setEnabled(False)
        self.pause_play_btn.setText("⏸️ Pause Playback")
        
        self.playback_stopped.emit()
        QMessageBox.information(self, "Playback Stopped", "Playback has been stopped.")
    
    def _on_clear_recording(self):
        """Handle clear recording button click"""
        reply = QMessageBox.question(
            self, "Clear Recording", 
            "Are you sure you want to clear all recorded actions?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.actions_list.clear()
            self.details_text.clear()
            self.actions_count = 0
            self.actions_label.setText("0")  # Just the number for the card
            self.recording_duration = 0
            self.duration_label.setText("00:00")
            # Disable save buttons when cleared
            self.save_file_btn.setEnabled(False)
            self.save_btn.setEnabled(False)
    
    def _demo_realtime_flow(self):
        """Demo real-time flow generation with progressive actions"""
        if self.is_recording:
            QMessageBox.warning(self, "Already Recording", 
                "Please stop current recording first!")
            return
        
        # Show info dialog
        reply = QMessageBox.information(self, "Real-Time Flow Demo", 
            "🎬 Demo Real-Time Flow Generation\n\n"
            "This will demonstrate:\n"
            "✨ Automatic node creation during recording\n"
            "🔗 Automatic connections between nodes\n"
            "📊 Complete START → Actions → END flow\n\n"
            "What will happen:\n"
            "1️⃣ Recording starts (START node created)\n"
            "2️⃣ 5 actions added progressively (1.5s delay)\n"
            "3️⃣ Each action creates a node immediately\n"
            "4️⃣ Nodes automatically connect\n"
            "5️⃣ Recording stops (END node created)\n\n"
            "👀 Watch the Flow Editor tab to see nodes appear!\n\n"
            "Ready to start demo?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        # Start recording
        self._on_start_recording()
        print("🎬 Demo started - watch Flow Editor tab!")
        
        # Schedule progressive actions
        import time
        from PyQt6.QtCore import QTimer
        
        demo_actions = [
            (1500, "🌐 Navigate: https://example.com/login", {
                "action_type": "navigate",
                "url": "https://example.com/login",
                "timestamp": time.time()
            }),
            (3000, "👆 Click: #login-button", {
                "action_type": "click",
                "selector": "#login-button",
                "element_text": "Login",
                "x": 150,
                "y": 300,
                "timestamp": time.time()
            }),
            (4500, "⌨️ Type: demo@example.com", {
                "action_type": "type",
                "selector": "#email",
                "value": "demo@example.com",
                "timestamp": time.time()
            }),
            (6000, "⌨️ Type: ********", {
                "action_type": "type",
                "selector": "#password",
                "value": "password123",
                "timestamp": time.time()
            }),
            (7500, "👆 Click: #submit", {
                "action_type": "click",
                "selector": "#submit",
                "element_text": "Submit",
                "x": 200,
                "y": 400,
                "timestamp": time.time()
            })
        ]
        
        # Add actions progressively
        for delay, action_text, action_data in demo_actions:
            QTimer.singleShot(delay, lambda at=action_text, ad=action_data: self._add_demo_action(at, ad))
        
        # Stop recording after all actions
        QTimer.singleShot(9000, self._stop_demo_recording)
    
    def _add_demo_action(self, action_text, action_data):
        """Add a demo action and log it"""
        self.add_action(action_text, action_data)
        print(f"✨ Demo action added: {action_text}")
    
    def _stop_demo_recording(self):
        """Stop demo recording and show summary"""
        self._on_stop_recording()
        
        # Show completion message
        QMessageBox.information(self, "Demo Complete! 🎉", 
            "✅ Real-Time Flow Demo Completed!\n\n"
            "📊 What you just saw:\n"
            "• START node appeared immediately\n"
            "• 5 action nodes created progressively\n"
            "• Automatic connections between all nodes\n"
            "• END node appeared at the end\n\n"
            "🎨 Check the Flow Editor tab to see:\n"
            "┌──────────┐\n"
                       "│▶️ START  │\n"
            "└────┬─────┘\n"
            "     │\n"
            "┌────▼──────────────────┐\n"
            "│🌐 Navigate: example.com│\n"
            "└────┬──────────────────┘\n"
            "     │\n"
            "┌────▼─────────────┐\n"
            "│👆 Click: #login  │\n"
            "└────┬─────────────┘\n"
            "     │\n"
            "┌────▼──────────────────┐\n"
            "│⌨️ Type: demo@...      │\n"
            "└────┬──────────────────┘\n"
            "     │\n"
            "┌────▼──────────────┐\n"
            "│⌨️ Type: ********  │\n"
            "└────┬──────────────┘\n"
            "     │\n"
            "┌────▼─────────────┐\n"
            "│👆 Click: #submit │\n"
            "└────┬─────────────┘\n"
            "     │\n"
            "┌────▼─────┐\n"
            "│⏹️ END    │\n"
            "└──────────┘\n\n"
            "🎯 This is how real-time flow works:\n"
            "• Every action you perform creates a node\n"
            "• Nodes connect automatically\n"
            "• Flow builds as you record!\n\n"
            "💡 Try it yourself:\n"
            "Click 'Start Recording' and perform actions\n"
            "in your browser to see real-time flow generation!")
    
    def get_recording_state(self):
        """Get current recording state"""
        return {
            'is_recording': self.is_recording,
            'is_paused': self.is_paused,
            'actions_count': self.actions_count,
            'duration': self.recording_duration
        }
    
    def _refresh_recordings_list(self):
        """Refresh the list of saved recordings"""
        from pathlib import Path
        
        self.recordings_list.clear()
        
        # Get recordings directory
        project_root = Path(__file__).resolve().parent.parent
        recordings_dir = project_root / "examples" / "recordings"
        
        print(f"🔍 Refreshing recordings from: {recordings_dir}")  # Debug
        
        if not recordings_dir.exists():
            recordings_dir.mkdir(parents=True, exist_ok=True)
            print("⚠️ Directory didn't exist, created it")  # Debug
            return
        
        # Get all JSON files
        json_files = sorted(recordings_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
        
        print(f"📁 Found {len(json_files)} JSON files")  # Debug
        
        for json_file in json_files:
            try:
                # Read file metadata
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Format display text
                filename = json_file.name
                actions_count = data.get('actions_count', len(data.get('actions', [])))
                created_at = data.get('created_at', 'N/A')
                if created_at != 'N/A':
                    # Format datetime
                    try:
                        dt = datetime.fromisoformat(created_at)
                        created_at = dt.strftime("%Y-%m-%d %H:%M:%S")
                    except:
                        pass
                
                duration = data.get('duration', 0)
                
                # Create display text
                display_text = f"📄 {filename}\n   ⏱️ {created_at} | 🎬 {actions_count} actions | ⏳ {duration}s"
                
                item = QListWidgetItem(display_text)
                item.setData(Qt.ItemDataRole.UserRole, str(json_file))
                self.recordings_list.addItem(item)
                
            except Exception as e:
                print(f"Error reading {json_file}: {e}")
        
        # Update count
        count = self.recordings_list.count()
        if count == 0:
            item = QListWidgetItem("No recordings found. Start recording to create one!")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.recordings_list.addItem(item)
        else:
            # Update last saved profile with the most recent file
            if json_files:
                self._update_last_saved_profile(json_files[0])
    
    def _on_recording_double_clicked(self, item: QListWidgetItem):
        """Handle double click on recording item - Load it"""
        filepath = item.data(Qt.ItemDataRole.UserRole)
        if filepath:
            self._load_recording_from_path(filepath)
    
    def _load_selected_recording(self):
        """Load the selected recording"""
        current_item = self.recordings_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "No Selection", "Please select a recording to load.")
            return
        
        filepath = current_item.data(Qt.ItemDataRole.UserRole)
        if filepath:
            self._load_recording_from_path(filepath)
    
    def _view_selected_recording(self):
        """View the selected recording"""
        current_item = self.recordings_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "No Selection", "Please select a recording to view.")
            return
        
        filepath = current_item.data(Qt.ItemDataRole.UserRole)
        if filepath:
            self._view_recording_from_path(filepath)
    
    def _delete_selected_recording(self):
        """Delete the selected recording"""
        current_item = self.recordings_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "No Selection", "Please select a recording to delete.")
            return
        
        filepath = current_item.data(Qt.ItemDataRole.UserRole)
        if not filepath:
            return
        
        from pathlib import Path
        filename = Path(filepath).name;
        
        reply = QMessageBox.question(
            self, "Delete Recording", 
            f"Are you sure you want to delete this recording?\n\n{filename}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                Path(filepath).unlink()
                QMessageBox.information(self, "Deleted", f"Recording deleted:\n{filename}")
                self._refresh_recordings_list()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete recording:\n{str(e)}")
    
    def _load_recording_from_path(self, filepath: str):
        """Load recording from file path"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Clear current actions
            self.actions_list.clear()
            self.actions_count = 0
            
            # Load actions
            actions = data.get('actions', [])
            for action in actions:
                action_type = action.get('action_type', action.get('action', 'unknown'))
                selector = action.get('selector', '')
                value = action.get('value', '')
                url = action.get('url', '')
                
                if url:
                    action_text = f"{action_type}: {url}"
                elif selector and value:
                    action_text = f"{action_type}: {selector} = {value}"
                elif selector:
                    action_text = f"{action_type}: {selector}"
                else:
                    action_text = f"{action_type}"
                
                self.add_action(action_text, action)
            
            # Enable save buttons if we loaded actions
            if self.actions_count > 0:
                self.save_file_btn.setEnabled(True)
                self.save_btn.setEnabled(True)
                self.convert_to_flow_btn.setEnabled(True)
            
            QMessageBox.information(self, "Loaded Successfully! ✅", 
                f"Recording loaded:\n{filepath}\n\n{len(actions)} actions loaded.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load recording:\n{str(e)}")
    
    def _view_recording_from_path(self, filepath: str):
        """View recording from file path"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                data = json.loads(content)
            
            # Format the content for display
            view_text = "=" * 60 + "\n"
            view_text += f"📄 RECORDING FILE: {filepath}\n"
            view_text += "=" * 60 + "\n\n"
            
            # Show metadata
            view_text += "📊 METADATA:\n"
            view_text += f"  • Version: {data.get('version', 'N/A')}\n"
            view_text += f"  • Created: {data.get('created_at', 'N/A')}\n"
            view_text += f"  • Actions Count: {data.get('actions_count', len(data.get('actions', [])))}\n"
            view_text += f"  • Duration: {data.get('duration', 0)} seconds\n\n"
            
            # Show actions
            actions = data.get('actions', [])
            view_text += f"🎬 ACTIONS ({len(actions)}):\n"
            view_text += "-" * 60 + "\n"
            
            for idx, action in enumerate(actions, 1):
                view_text += f"\n[{idx}] "
                action_type = action.get('action_type', action.get('action', 'unknown'))
                view_text += f"Type: {action_type}\n"
                
                if 'url' in action and action['url']:
                    view_text += f"    URL: {action['url']}\n"
                if 'selector' in action and action['selector']:
                    view_text += f"    Selector: {action['selector']}\n"
                if 'value' in action and action['value']:
                    view_text += f"    Value: {action['value']}\n"
                if 'x' in action and 'y' in action:
                    view_text += f"    Position: ({action['x']}, {action['y']})\n"
                if 'timestamp' in action:
                    view_text += f"    Timestamp: {action['timestamp']}\n"
            
            view_text += "\n" + "=" * 60 + "\n"
            view_text += "📝 RAW JSON:\n"
            view_text += "=" * 60 + "\n"
            view_text += json.dumps(data, indent=2, ensure_ascii=False)
            
            # Display in details text area
            self.details_text.setText(view_text)
            
            from pathlib import Path
            filename = Path(filepath).name
            QMessageBox.information(self, "File Viewed", 
                f"Recording file:\n{filename}\n\n{len(actions)} actions found.")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to view recording:\n{str(e)}")
    
    def _update_last_saved_profile(self, file_path):
        """Update the last saved recording profile display"""
        try:
            from pathlib import Path
            if isinstance(file_path, str):
                file_path = Path(file_path)
            
            # Update filename
            self.last_saved_filename.setText(file_path.name)
            
            # Get file info
            file_stat = file_path.stat()
            file_size_kb = file_stat.st_size / 1024
            
            # Update file size
            if file_size_kb < 1024:
                self.last_saved_size.setText(f"{file_size_kb:.1f} KB")
            else:
                self.last_saved_size.setText(f"{file_size_kb/1024:.2f} MB")
            
            # Update timestamp
            modified_time = datetime.fromtimestamp(file_stat.st_mtime)
            self.last_saved_timestamp.setText(modified_time.strftime("%Y-%m-%d %H:%M:%S"))
            
            # Load file to get actions count and duration
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            actions_count = data.get('actions_count', len(data.get('actions', [])))
            duration = data.get('duration', 0)
            
            # Update actions count
            self.last_saved_actions.setText(str(actions_count))
            
            # Update duration
            if duration < 60:
                self.last_saved_duration.setText(f"{int(duration)}s")
            elif duration < 3600:
                minutes = int(duration // 60)
                seconds = int(duration % 60)
                self.last_saved_duration.setText(f"{minutes}:{seconds:02d}")
            else:
                hours = int(duration // 3600)
                minutes = int((duration % 3600) // 60)
                self.last_saved_duration.setText(f"{hours}h {minutes}m")
            
        except Exception as e:
            print(f"❌ Error updating last saved profile: {e}")
            self.last_saved_filename.setText("Error loading file info")
    
    def _open_recordings_folder(self):
        """Open the recordings folder in file explorer"""
        from pathlib import Path
        project_root = Path(__file__).resolve().parent.parent
        recordings_dir = project_root / "examples" / "recordings"
        recordings_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            import subprocess
            import platform
            
            if platform.system() == 'Windows':
                subprocess.run(['explorer', str(recordings_dir)])
            elif platform.system() == 'Darwin':  # macOS
                subprocess.run(['open', str(recordings_dir)])
            else:  # Linux
                subprocess.run(['xdg-open', str(recordings_dir)])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not open folder:\n{e}")
    
    def _load_last_saved_file(self):
        """Load the most recent recording into the actions list"""
        from pathlib import Path
        project_root = Path(__file__).resolve().parent.parent
        recordings_dir = project_root / "examples" / "recordings"
        
        if not recordings_dir.exists():
            QMessageBox.warning(self, "No Recordings", "No recordings folder found!")
            return
        
        recordings = sorted(recordings_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
        if not recordings:
            QMessageBox.warning(self, "No Recordings", "No recordings found!")
            return
        
        # Load the most recent file
        self._load_recording_from_path(str(recordings[0]))

    # ==================== REAL-TIME RECORDING METHODS ====================
    
    def _init_realtime_connection(self):
        """Initialize WebSocket connection to FastAPI server"""
        try:
            from PyQt6.QtWebSockets import QWebSocket
            from PyQt6.QtCore import QUrl
            
            self.websocket_client = QWebSocket()
            self.websocket_client.connected.connect(self._on_websocket_connected)
            self.websocket_client.disconnected.connect(self._on_websocket_disconnected)
            self.websocket_client.textMessageReceived.connect(self._on_websocket_message)
            self.websocket_client.error.connect(self._on_websocket_error)
            
            # Connect to FastAPI server
            ws_url = QUrl("ws://127.0.0.1:8000/ws")
            self.websocket_client.open(ws_url)
            
            print("🔌 Connecting to WebSocket server...")
            
        except ImportError:
            print("⚠️ PyQt6.QtWebSockets not available. Install with: pip install PyQt6-WebEngine")
            self.websocket_client = None
        except Exception as e:
            print(f"❌ Failed to initialize WebSocket: {e}")
            self.websocket_client = None
    
    def _on_websocket_connected(self):
        """Called when WebSocket connects"""
        print("✅ WebSocket connected to FastAPI server!")
        if hasattr(self, 'status_label'):
            # Update status label to show connection
            pass
    
    def _on_websocket_disconnected(self):
        """Called when WebSocket disconnects"""
        print("⚠️ WebSocket disconnected")
    
    def _on_websocket_error(self, error):
        """Called when WebSocket error occurs"""
        print(f"❌ WebSocket error: {error}")
    
    def _on_websocket_message(self, message: str):
        """Handle incoming WebSocket messages with actions"""
        try:
            import json
            data = json.loads(message)
            
            if data.get("type") == "action":
                action_data = data.get("data", {})
                print(f"📥 Received action: {action_data.get('action_type')} | {action_data.get('xpath', 'N/A')}")
                
                # Add to actions list
                self._add_action_to_list(action_data)
                
                # Auto-create flow node if flow editor is available
                if self.flow_editor:
                    self._create_flow_node_from_action(action_data)
                
                # Update stats
                self.actions_count += 1
                
        except Exception as e:
            print(f"❌ Error processing WebSocket message: {e}")
    
    def _add_action_to_list(self, action_data: dict):
        """Add action to the UI list"""
        action_type = action_data.get("action_type", "unknown")
        xpath = action_data.get("xpath", "")
        value = action_data.get("value", "")
        url = action_data.get("url", "")
        
        # Format display text
        if action_type == "click":
            display_text = f"🖱️ Click: {xpath[:50]}"
        elif action_type == "input":
            display_text = f"⌨️ Type: {value} → {xpath[:50]}"
        elif action_type == "select":
            display_text = f"📋 Select: {value} → {xpath[:50]}"
        elif action_type == "navigate":
            display_text = f"🌐 Navigate: {url}"
        else:
            display_text = f"⚡ {action_type}: {xpath[:50]}"
        
        # Add to list widget
        if hasattr(self, 'actions_list'):
            item = QListWidgetItem(display_text)
            self.actions_list.addItem(item)
            self.actions_list.scrollToBottom()
    
    def _create_flow_node_from_action(self, action_data: dict):
        """Create flow node in Flow Editor from action data"""
        try:
            action_type = action_data.get("action_type", "unknown")
            xpath = action_data.get("xpath", "")
            value = action_data.get("value", "")
            url = action_data.get("url", "")
            
            # Map action types to flow node types
            node_config = {
                "loop": {
                    "type": "loop",
                    "label": "🔄 Loop",
                    "config": {
                        "loop_type": "For",
                        "for_from": "1",
                        "for_to": "10",
                        "note": ""
                    }
                },
                "loop_v2": {
                    "type": "loop_v2",
                    "label": "🔁 Loop V2",
                    "config": {
                        "loop_type": "For",
                        "for_from": "1",
                        "for_to": "10",
                        "note": ""
                    }
                },
                "click": {
                    "type": "click",
                    "label": "🖱️ Click",
                    "config": {
                        "selector": xpath,
                        "selector_type": "xpath",
                        "wait_before": 0.5,
                        "wait_after": 0.5
                    }
                },
                "input": {
                    "type": "type",
                    "label": f"⌨️ Type: {value[:20]}",
                    "config": {
                        "selector": xpath,
                        "selector_type": "xpath",
                        "text": value,
                        "clear_first": False,
                        "wait_before": 0.3
                    }
                },
                "select": {
                    "type": "select",
                    "label": f"📋 Select: {value}",
                    "config": {
                        "selector": xpath,
                        "selector_type": "xpath",
                        "value": value,
                        "wait_before": 0.3
                    }
                },
                "navigate": {
                    "type": "navigate",
                    "label": "🌐 Navigate",
                    "config": {
                        "url": url,
                        "wait_for_load": True
                    }
                }
            }
            
            if action_type in node_config:
                node_data = node_config[action_type]
                
                # Call Flow Editor's add_node method
                if self.flow_editor and hasattr(self.flow_editor, 'add_node'):
                    add_node = getattr(self.flow_editor, 'add_node', None)
                    if add_node:
                        add_node(
                            node_type=node_data["type"],
                            label=node_data["label"],
                            config=node_data["config"]
                        )
                        print(f"✅ Created flow node: {node_data['label']}")
                elif self.flow_editor and hasattr(self.flow_editor, 'scene'):
                    # Alternative: try scene's add_node
                    scene = getattr(self.flow_editor, 'scene', None)
                    if scene and callable(scene):
                        scene_obj = scene()
                        if scene_obj and hasattr(scene_obj, 'add_node'):
                            add_node = getattr(scene_obj, 'add_node', None)
                            if add_node:
                                add_node(
                                    node_type=node_data["type"],
                                    config=node_data["config"]
                                )
                                print(f"✅ Created flow node: {node_data['label']}")
                else:
                    print(f"⚠️ Flow editor doesn't have add_node method")
                    
        except Exception as e:
            print(f"❌ Error creating flow node: {e}")
    
    def _try_inject_if_browser_exists(self):
        """Try to inject script if browser already exists (no error if not found)"""
        try:
            # Try to get active driver from parent
            parent = self.parent()
            if parent and hasattr(parent, 'active_drivers'):
                active_drivers = getattr(parent, 'active_drivers', None)
                if active_drivers and isinstance(active_drivers, dict) and active_drivers:
                    self.active_driver = list(active_drivers.values())[-1]
                # Browser exists, inject now
                if self._inject_recorder_script_silent():
                    print("✅ Recording started with existing browser")
                    QMessageBox.information(self, "Recording Started",
                        "✅ Real-time recording is now active!\n\n"
                        "Actions in the browser will be captured automatically.")
            else:
                # No browser yet, that's OK
                print("⏸️ Recording mode ON - waiting for browser launch...")
                QMessageBox.information(self, "Recording Ready",
                    "🎬 Recording mode is ON!\n\n"
                    "When you launch a browser profile, recording will start automatically.\n\n"
                    "Go to 'Browser Profiles' tab → Click '🚀 Launch Browser'")
        except Exception as e:
            print(f"⚠️ Browser check error: {e}")
            # Not a critical error, recording will work when browser launches
    
    def _inject_recorder_script_silent(self):
        """Inject script silently (no dialog if fails), returns True if successful"""
        try:
            if not self.active_driver:
                return False
            
            from pathlib import Path
            
            # Read recorder script
            script_path = Path(__file__).parent.parent / "scripts" / "realtime_recorder.js"
            
            if not script_path.exists():
                print(f"❌ Script not found: {script_path}")
                return False
            
            with open(script_path, "r", encoding="utf-8") as f:
                js_code = f.read()
            
            # Inject script
            self.active_driver.execute_script(js_code)
            print("📝 Recorder script injected!")
            
            # Start recording
            self.active_driver.execute_script("""
                if (window.realtimeRecorder) {
                    window.realtimeRecorder.startRecording();
                    console.log('🔴 Real-time recording started!');
                    return true;
                }
            """)
            
            return True
            
        except Exception as e:
            print(f"⚠️ Injection failed: {e}")
            return False
    
    def _inject_recorder_script(self):
        """Inject real-time recorder script into Selenium browser (with user feedback)"""
        # Get active driver from parent window
        if not hasattr(self, 'active_driver') or not self.active_driver:
            # Try to get from parent's active_drivers
            parent = self.parent()
            if parent and hasattr(parent, 'active_drivers'):
                active_drivers = getattr(parent, 'active_drivers', None)
                if active_drivers and isinstance(active_drivers, dict) and active_drivers:
                    # Get the most recently used driver
                    self.active_driver = list(active_drivers.values())[-1]
            else:
                QMessageBox.warning(self, "No Browser", 
                    "Please launch a browser profile first!\n\n"
                    "Use 'Browser Profiles' tab → Select profile → Click '🚀 Launch Browser'")
                return False
        
        try:
            from pathlib import Path
            
            # Read recorder script
            script_path = Path(__file__).parent.parent / "scripts" / "realtime_recorder.js"
            
            if not script_path.exists():
                QMessageBox.critical(self, "Script Not Found",
                    f"Recorder script not found at:\n{script_path}")
                return False
            
            with open(script_path, "r", encoding="utf-8") as f:
                js_code = f.read()
            
            # Inject script into Selenium browser using execute_script
            self.active_driver.execute_script(js_code)
            print("📝 Recorder script injected into Selenium browser!")
            
            # Start recording
            self.active_driver.execute_script("""
                if (window.realtimeRecorder) {
                    window.realtimeRecorder.startRecording();
                    console.log('🔴 Real-time recording started!');
                    return true;
                } else {
                    console.error('❌ Recorder not initialized');
                    return false;
                }
            """)
            
            print("🎬 Real-time recording started in browser!")
            QMessageBox.information(self, "Recording Started",
                "✅ Real-time recording is now active!\n\n"
                "All your actions in the browser will be:\n"
                "• Captured with XPath selectors\n"
                "• Sent to Flow Editor in real-time\n"
                "• Displayed as flow nodes automatically\n\n"
                "Start interacting with the webpage!")
            
            return True
                
        except Exception as e:
            QMessageBox.critical(self, "Injection Failed",
                f"Failed to inject recorder script:\n\n{e}\n\n"
                f"Make sure:\n"
                f"1. Browser window is open and active\n"
                f"2. You have permission to execute scripts\n"
                f"3. The browser is not in private/incognito mode")
            return False
    
    # ==================== FLOW EDITOR RECORDING METHODS ====================
    
    def _init_flow_recorder(self):
        """Initialize Flow Editor Recorder"""
        try:
            from automation.flow_editor_recorder import get_flow_recorder
            self.flow_recorder = get_flow_recorder()
            print("✅ Flow Editor Recorder initialized")
        except Exception as e:
            print(f"⚠️ Failed to init Flow Recorder: {e}")
            self.flow_recorder = None
    
    def _start_flow_recording(self):
        """Start recording Flow Editor actions"""
        if not self.flow_recorder:
            print("⚠️ Flow Recorder not available")
            return
        
        try:
            # Get initial state from Flow Editor if available
            initial_state = None
            if self.flow_editor and hasattr(self.flow_editor, 'get_flow_data'):
                initial_state = self.flow_editor.get_flow_data()
            
            session_id = self.flow_recorder.start_recording(initial_state)
            print(f"🎬 Flow Editor Recording started: {session_id}")
            
            # Connect Flow Editor signals to recorder
            self._connect_flow_editor_signals()
            
        except Exception as e:
            print(f"❌ Failed to start Flow Recording: {e}")
    
    def _stop_flow_recording(self):
        """Stop recording Flow Editor actions"""
        if not self.flow_recorder or not self.flow_recorder.is_recording:
            return
        
        try:
            # Get final state
            final_state = None
            if self.flow_editor and hasattr(self.flow_editor, 'get_flow_data'):
                final_state = self.flow_editor.get_flow_data()
            
            result = self.flow_recorder.stop_recording(final_state)
            
            print(f"⏹️ Flow Editor Recording stopped")
            print(f"💾 Saved to: {result.get('filepath')}")
            print(f"📊 Total Flow actions: {result.get('total_actions', 0)}")
            
            # Disconnect signals
            self._disconnect_flow_editor_signals()
            
            # Show notification
            if result.get('total_actions', 0) > 0:
                QMessageBox.information(self, "Flow Recording Saved",
                    f"✅ Flow Editor actions saved!\n\n"
                    f"📁 File: {result.get('filepath')}\n"
                    f"📊 Total actions: {result.get('total_actions')}\n"
                    f"⏱️ Duration: {result.get('duration', 0):.2f}s\n\n"
                    f"Check recordings/test/ folder for the file.")
            
        except Exception as e:
            print(f"❌ Failed to stop Flow Recording: {e}")
    
    def _connect_flow_editor_signals(self):
        """Connect Flow Editor signals to recorder"""
        if not self.flow_editor or not self.flow_recorder:
            return
        
        try:
            # Connect các signals nếu Flow Editor có
            if hasattr(self.flow_editor, 'node_added'):
                self.flow_editor.node_added.connect(self._on_flow_node_added)
            if hasattr(self.flow_editor, 'node_deleted'):
                self.flow_editor.node_deleted.connect(self._on_flow_node_deleted)
            if hasattr(self.flow_editor, 'node_moved'):
                self.flow_editor.node_moved.connect(self._on_flow_node_moved)
            if hasattr(self.flow_editor, 'nodes_connected'):
                self.flow_editor.nodes_connected.connect(self._on_flow_nodes_connected)
            
            print("✅ Flow Editor signals connected")
        except Exception as e:
            print(f"⚠️ Failed to connect signals: {e}")
    
    def _disconnect_flow_editor_signals(self):
        """Disconnect Flow Editor signals"""
        if not self.flow_editor:
            return
        
        try:
            if hasattr(self.flow_editor, 'node_added'):
                self.flow_editor.node_added.disconnect(self._on_flow_node_added)
            if hasattr(self.flow_editor, 'node_deleted'):
                self.flow_editor.node_deleted.disconnect(self._on_flow_node_deleted)
            if hasattr(self.flow_editor, 'node_moved'):
                self.flow_editor.node_moved.disconnect(self._on_flow_node_moved)
            if hasattr(self.flow_editor, 'nodes_connected'):
                self.flow_editor.nodes_connected.disconnect(self._on_flow_nodes_connected)
            
            print("✅ Flow Editor signals disconnected")
        except Exception as e:
            print(f"⚠️ Failed to disconnect signals: {e}")
    
    def _on_flow_node_added(self, node_id, node_type, position, data):
        """Handle Flow Editor node added"""
        if self.flow_recorder and self.flow_recorder.is_recording:
            self.flow_recorder.record_add_node(node_id, node_type, position, data)
            print(f"📝 Recorded: Add node {node_type}")
    
    def _on_flow_node_deleted(self, node_id, node_data):
        """Handle Flow Editor node deleted"""
        if self.flow_recorder and self.flow_recorder.is_recording:
            self.flow_recorder.record_delete_node(node_id, node_data)
            print(f"📝 Recorded: Delete node {node_id}")
    
    def _on_flow_node_moved(self, node_id, old_pos, new_pos):
        """Handle Flow Editor node moved"""
        if self.flow_recorder and self.flow_recorder.is_recording:
            self.flow_recorder.record_move_node(node_id, old_pos, new_pos)
            print(f"📝 Recorded: Move node {node_id}")
    
    def _on_flow_nodes_connected(self, conn_id, source_id, target_id):
        """Handle Flow Editor nodes connected"""
        if self.flow_recorder and self.flow_recorder.is_recording:
            self.flow_recorder.record_connect_nodes(conn_id, source_id, target_id)
            print(f"📝 Recorded: Connect {source_id} → {target_id}")




