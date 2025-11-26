"""
Global System Recorder Panel - GUI for recording ALL computer activities
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QGroupBox, QMessageBox, QFileDialog
)
from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtGui import QFont
import json

from gui.styles import (
    PRIMARY, SECONDARY, SUCCESS, DANGER,
    BG_DARK, BG_LIGHT, CARD_BG,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER
)


class GlobalRecorderPanel(QWidget):
    """Panel for recording all system activities"""
    
    recording_started = pyqtSignal()
    recording_stopped = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.recorder = None
        self.is_recording = False
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_stats)
        
        self._init_recorder()
        self._init_ui()
    
    def _init_recorder(self):
        """Initialize the global recorder"""
        try:
            from automation.global_recorder import get_recorder
            self.recorder = get_recorder()
            print("✅ Global System Recorder initialized")
        except ImportError as e:
            print(f"❌ Failed to import recorder: {e}")
            print("⚠️ Please install required packages: pip install pynput pygetwindow Pillow")
            self.recorder = None
    
    def _init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # ========== HEADER ==========
        header = QWidget()
        header.setFixedHeight(80)
        header.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #DC2626, stop:1 #EF4444);
                border-radius: 12px;
            }}
        """)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        title = QLabel("🎥 Global System Activity Recorder")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Records ALL activities: Keyboard, Mouse, Screenshots, Active Apps")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.9);")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        
        # ========== WARNING ==========
        warning_box = QGroupBox("⚠️ PRIVACY WARNING")
        warning_box.setStyleSheet(f"""
            QGroupBox {{
                background: #FEF3C7;
                border: 2px solid #F59E0B;
                border-radius: 10px;
                padding: 15px;
                margin-top: 10px;
                font-weight: bold;
                color: #92400E;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
            }}
        """)
        warning_layout = QVBoxLayout()
        
        warning_text = QLabel(
            "This tool records EVERYTHING you do on your computer:\n"
            "• All keyboard inputs (passwords, messages, etc.)\n"
            "• All mouse clicks and movements\n"
            "• Screenshots of your screen every 30 seconds\n"
            "• All active applications\n\n"
            "⚠️ Use responsibly! Only record your own activities.\n"
            "🔒 Keep recordings secure and private."
        )
        warning_text.setWordWrap(True)
        warning_text.setStyleSheet("color: #92400E; background: transparent; font-weight: normal;")
        warning_layout.addWidget(warning_text)
        
        warning_box.setLayout(warning_layout)
        layout.addWidget(warning_box)
        
        # ========== CONTROLS ==========
        controls_group = QGroupBox("Recording Controls")
        controls_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 20px;
                margin-top: 10px;
                font-weight: 600;
                font-size: 11pt;
            }}
        """)
        controls_layout = QVBoxLayout()
        controls_layout.setSpacing(15)
        
        # Start button
        self.start_btn = QPushButton("🔴 START GLOBAL RECORDING")
        self.start_btn.setMinimumHeight(60)
        self.start_btn.clicked.connect(self._on_start_recording)
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {SUCCESS}, stop:1 #10B981);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 15px;
                font-weight: 800;
                font-size: 14pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #16A34A, stop:1 #059669);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        controls_layout.addWidget(self.start_btn)
        
        # Stop button
        self.stop_btn = QPushButton("⏹️ STOP RECORDING")
        self.stop_btn.setMinimumHeight(60)
        self.stop_btn.clicked.connect(self._on_stop_recording)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 {DANGER}, stop:1 #F87171);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 15px;
                font-weight: 800;
                font-size: 14pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #DC2626, stop:1 #EF4444);
            }}
            QPushButton:disabled {{
                background: {BG_LIGHT};
                color: {TEXT_MUTED};
            }}
        """)
        controls_layout.addWidget(self.stop_btn)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)
        
        # ========== STATISTICS ==========
        stats_group = QGroupBox("📊 Recording Statistics")
        stats_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 20px;
                margin-top: 10px;
                font-weight: 600;
                font-size: 11pt;
            }}
        """)
        stats_layout = QVBoxLayout()
        
        # Stats display
        stats_container = QWidget()
        stats_container.setStyleSheet(f"background: {BG_DARK}; border-radius: 8px; padding: 15px;")
        stats_grid = QVBoxLayout(stats_container)
        stats_grid.setSpacing(10)
        
        self.session_label = QLabel("Session: Not recording")
        self.session_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.session_label.setStyleSheet(f"color: {TEXT_PRIMARY}; background: transparent;")
        stats_grid.addWidget(self.session_label)
        
        self.duration_label = QLabel("Duration: 00:00:00")
        self.duration_label.setFont(QFont("Segoe UI", 10))
        self.duration_label.setStyleSheet(f"color: {TEXT_SECONDARY}; background: transparent;")
        stats_grid.addWidget(self.duration_label)
        
        self.actions_label = QLabel("Total Actions: 0")
        self.actions_label.setFont(QFont("Segoe UI", 10))
        self.actions_label.setStyleSheet(f"color: {TEXT_SECONDARY}; background: transparent;")
        stats_grid.addWidget(self.actions_label)
        
        stats_layout.addWidget(stats_container)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # ========== LOG ==========
        log_group = QGroupBox("📝 Activity Log (Last 100 events)")
        log_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 10px;
                padding: 20px;
                margin-top: 10px;
                font-weight: 600;
                font-size: 11pt;
            }}
        """)
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        self.log_text.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 10px;
                font-family: 'Consolas', monospace;
                font-size: 9pt;
            }}
        """)
        log_layout.addWidget(self.log_text)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        # ========== FILE ACTIONS ==========
        file_actions = QHBoxLayout()
        file_actions.setSpacing(10)
        
        open_folder_btn = QPushButton("📁 Open Recordings Folder")
        open_folder_btn.setMinimumHeight(45)
        open_folder_btn.clicked.connect(self._open_recordings_folder)
        open_folder_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 700;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: {SECONDARY};
            }}
        """)
        file_actions.addWidget(open_folder_btn)
        
        view_recording_btn = QPushButton("👁️ View Recording")
        view_recording_btn.setMinimumHeight(45)
        view_recording_btn.clicked.connect(self._view_recording)
        view_recording_btn.setStyleSheet(f"""
            QPushButton {{
                background: {SUCCESS};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 700;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: #16A34A;
            }}
        """)
        file_actions.addWidget(view_recording_btn)
        
        layout.addLayout(file_actions)
        
        layout.addStretch()
        
        # Check if recorder is available
        if not self.recorder:
            self._show_installation_required()
    
    def _show_installation_required(self):
        """Show installation required message"""
        self.start_btn.setEnabled(False)
        self.log_text.append("❌ Required packages not installed!\n")
        self.log_text.append("📦 Please run: install_global_recorder.bat\n")
        self.log_text.append("Or manually: pip install pynput pygetwindow Pillow\n")
    
    def _on_start_recording(self):
        """Start global recording"""
        if not self.recorder:
            QMessageBox.critical(self, "Not Available", 
                "Global System Recorder is not available.\n\n"
                "Please install required packages:\n"
                "pip install pynput pygetwindow Pillow")
            return
        
        # Confirm with user
        reply = QMessageBox.warning(self, "⚠️ Privacy Warning", 
            "You are about to record ALL computer activities:\n\n"
            "• All keyboard inputs (including passwords)\n"
            "• All mouse clicks and movements\n"
            "• Screenshots every 30 seconds\n"
            "• All active applications\n\n"
            "This will continue until you click STOP.\n\n"
            "Do you want to continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        try:
            session_id = self.recorder.start_recording()
            self.is_recording = True
            
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            
            self.session_label.setText(f"Session: {session_id}")
            self.log_text.append(f"🔴 Recording started: {session_id}\n")
            
            self.update_timer.start(1000)  # Update every second
            
            self.recording_started.emit()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start recording:\n{e}")
    
    def _on_stop_recording(self):
        """Stop global recording"""
        if not self.recorder or not self.is_recording:
            return
        
        try:
            self.update_timer.stop()
            result = self.recorder.stop_recording()
            self.is_recording = False
            
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            
            self.log_text.append(f"⏹️ Recording stopped\n")
            self.log_text.append(f"📁 Saved: {result.get('file', 'Unknown')}\n")
            self.log_text.append(f"📊 Total actions: {result.get('total_actions', 0)}\n\n")
            
            self.recording_stopped.emit()
            
            # Show summary
            QMessageBox.information(self, "Recording Saved", 
                f"Recording has been saved!\n\n"
                f"📁 File: {result.get('file')}\n"
                f"📊 Total actions: {result.get('total_actions')}\n\n"
                f"Click 'View Recording' to see details.")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to stop recording:\n{e}")
    
    def _update_stats(self):
        """Update recording statistics"""
        if not self.recorder or not self.is_recording:
            return
        
        try:
            status = self.recorder.get_status()
            
            duration = int(status.get('duration', 0))
            hours = duration // 3600
            minutes = (duration % 3600) // 60
            seconds = duration % 60
            
            self.duration_label.setText(f"Duration: {hours:02d}:{minutes:02d}:{seconds:02d}")
            self.actions_label.setText(f"Total Actions: {status.get('total_actions', 0)}")
            
        except Exception as e:
            print(f"❌ Error updating stats: {e}")
    
    def _open_recordings_folder(self):
        """Open the recordings folder"""
        try:
            from pathlib import Path
            import os
            
            recordings_dir = Path("logs/system_recordings")
            recordings_dir.mkdir(parents=True, exist_ok=True)
            
            os.startfile(str(recordings_dir.absolute()))
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to open folder:\n{e}")
    
    def _view_recording(self):
        """View a recording file"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select Recording File", 
            "logs/system_recordings", 
            "JSON Files (*.json)"
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Create viewer window
            viewer = QMessageBox(self)
            viewer.setWindowTitle("Recording Viewer")
            viewer.setIcon(QMessageBox.Icon.Information)
            
            summary = f"""
📊 Recording Summary

Session ID: {data.get('session_id')}
Start Time: {data.get('start_time')}
End Time: {data.get('end_time')}
Duration: {data.get('duration_seconds', 0):.2f} seconds
Total Actions: {data.get('total_actions')}

Actions by Type:
"""
            stats = data.get('statistics', {}).get('by_type', {})
            for action_type, count in sorted(stats.items(), key=lambda x: -x[1]):
                summary += f"  • {action_type}: {count}\n"
            
            viewer.setText(summary)
            viewer.setDetailedText(json.dumps(data, indent=2))
            viewer.exec()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load recording:\n{e}")
