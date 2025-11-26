"""
Unified Recorder Panel - Gộp cả Browser Automation và Live Computer Activity Monitor
Combines both browser automation recording and system-wide activity monitoring
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QMessageBox, QTextEdit, QGroupBox, QFrame,
    QTabWidget
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime

from gui.styles import (
    PRIMARY, SUCCESS, DANGER,
    BG_DARK, BG_MEDIUM, BG_LIGHT, CARD_BG,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER
)


class UnifiedRecorderPanel(QWidget):
    """
    Unified Recorder Panel - Gộp Browser Recorder và System Monitor
    """
    
    # Signals
    recording_started = pyqtSignal(str)  # mode: "browser" or "system"
    recording_stopped = pyqtSignal(str, dict)  # mode, data
    recording_saved = pyqtSignal(str)  # filepath
    
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.is_recording = False
        self.recording_mode = "browser"  # "browser" or "system"
        self.current_profile_id = None
        self.activity_count = 0
        
        # Recording file tracking
        self.current_recording_file = None
        self.session_id = None
        
        # Components
        self.browser_recorder = None
        self.system_monitor = None
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialize unified UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header panel
        header = self._create_header()
        layout.addWidget(header)
        
        # Main content
        content = self._create_content()
        layout.addWidget(content, 1)
        
    def _create_header(self) -> QWidget:
        """Create header with mode selector and controls"""
        header = QFrame()
        header.setStyleSheet(f"""
            QFrame {{
                background: {CARD_BG};
                border-bottom: 2px solid {PRIMARY};
            }}
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("🎬 Activity Recorder")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PRIMARY};")
        layout.addWidget(title)
        
        # Mode selector
        mode_label = QLabel("Mode:")
        mode_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 11pt;")
        layout.addWidget(mode_label)
        
        self.mode_combo = QComboBox()
        self.mode_combo.addItems([
            "🌐 Browser Automation",
            "💻 System Activity Monitor"
        ])
        self.mode_combo.setStyleSheet(f"""
            QComboBox {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                padding: 8px 12px;
                border-radius: 6px;
                font-size: 11pt;
                min-width: 200px;
            }}
            QComboBox:hover {{
                border-color: {PRIMARY};
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 10px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {TEXT_PRIMARY};
                margin-right: 5px;
            }}
            QComboBox QAbstractItemView {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                selection-background-color: {PRIMARY};
                outline: none;
            }}
        """)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        layout.addWidget(self.mode_combo)
        
        layout.addStretch()
        
        # Status indicator
        self.status_label = QLabel("⚪ Ready")
        self.status_label.setStyleSheet(f"""
            background: {BG_DARK};
            color: {TEXT_SECONDARY};
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 10pt;
            font-weight: bold;
        """)
        layout.addWidget(self.status_label)
        
        # Activity counter
        self.activity_counter = QLabel("0 actions")
        self.activity_counter.setStyleSheet(f"""
            background: {BG_DARK};
            color: {TEXT_SECONDARY};
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 10pt;
        """)
        layout.addWidget(self.activity_counter)
        
        # Start button
        self.start_btn = QPushButton("▶️ START RECORDING")
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background: {SUCCESS};
                color: white;
                border: none;
                padding: 10px 24px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 11pt;
            }}
            QPushButton:hover {{
                background: #27ae60;
            }}
            QPushButton:pressed {{
                background: #229954;
            }}
            QPushButton:disabled {{
                background: {BG_MEDIUM};
                color: {TEXT_MUTED};
            }}
        """)
        self.start_btn.clicked.connect(self._start_recording)
        layout.addWidget(self.start_btn)
        
        # Stop button
        self.stop_btn = QPushButton("⏹️ STOP")
        self.stop_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DANGER};
                color: white;
                border: none;
                padding: 10px 24px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 11pt;
            }}
            QPushButton:hover {{
                background: #c0392b;
            }}
            QPushButton:pressed {{
                background: #a93226;
            }}
            QPushButton:disabled {{
                background: {BG_MEDIUM};
                color: {TEXT_MUTED};
            }}
        """)
        self.stop_btn.clicked.connect(self._stop_recording)
        self.stop_btn.setEnabled(False)
        layout.addWidget(self.stop_btn)
        
        return header
    
    def _create_content(self) -> QWidget:
        """Create main content area"""
        content = QWidget()
        content.setStyleSheet(f"background: {BG_DARK};")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Tab widget for different views
        self.content_tabs = QTabWidget()
        self.content_tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {BORDER};
                background: {CARD_BG};
                border-radius: 8px;
            }}
            QTabBar::tab {{
                background: {BG_MEDIUM};
                color: {TEXT_SECONDARY};
                padding: 10px 20px;
                border: 1px solid {BORDER};
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background: {CARD_BG};
                color: {PRIMARY};
                font-weight: bold;
            }}
            QTabBar::tab:hover {{
                background: {BG_LIGHT};
            }}
        """)
        
        # Instructions tab
        instructions = self._create_instructions_tab()
        self.content_tabs.addTab(instructions, "📖 Instructions")
        
        # Activity log tab
        self.activity_log = self._create_activity_log_tab()
        self.content_tabs.addTab(self.activity_log, "📝 Activity Log")
        
        # Settings tab
        settings = self._create_settings_tab()
        self.content_tabs.addTab(settings, "⚙️ Settings")
        
        layout.addWidget(self.content_tabs)
        
        return content
    
    def _create_instructions_tab(self) -> QWidget:
        """Create instructions tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Browser mode instructions
        browser_group = QGroupBox("🌐 Browser Automation Mode")
        browser_group.setStyleSheet(f"""
            QGroupBox {{
                color: {PRIMARY};
                font-weight: bold;
                font-size: 12pt;
                border: 2px solid {BORDER};
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 15px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }}
        """)
        browser_layout = QVBoxLayout(browser_group)
        
        browser_text = QLabel(
            "📌 Records browser interactions:\n\n"
            "• Click elements on web pages\n"
            "• Type text into input fields\n"
            "• Navigate between pages\n"
            "• Select dropdown options\n"
            "• All actions are captured with XPath/CSS selectors\n\n"
            "💡 Perfect for web automation and testing!"
        )
        browser_text.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 11pt; line-height: 1.6;")
        browser_text.setWordWrap(True)
        browser_layout.addWidget(browser_text)
        
        layout.addWidget(browser_group)
        
        # System mode instructions
        system_group = QGroupBox("💻 System Activity Monitor Mode")
        system_group.setStyleSheet(f"""
            QGroupBox {{
                color: {SUCCESS};
                font-weight: bold;
                font-size: 12pt;
                border: 2px solid {BORDER};
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 15px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }}
        """)
        system_layout = QVBoxLayout(system_group)
        
        system_text = QLabel(
            "📌 Records ALL computer activities:\n\n"
            "• Keyboard inputs (all keys pressed)\n"
            "• Mouse clicks and movements\n"
            "• Mouse scrolling\n"
            "• Active window information\n"
            "• Screenshots at intervals\n"
            "• Timestamps for everything\n\n"
            "💡 Perfect for documenting workflows or creating tutorials!"
        )
        system_text.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 11pt; line-height: 1.6;")
        system_text.setWordWrap(True)
        system_layout.addWidget(system_text)
        
        layout.addWidget(system_group)
        
        layout.addStretch()
        
        return widget
    
    def _create_activity_log_tab(self) -> QTextEdit:
        """Create activity log tab"""
        log = QTextEdit()
        log.setReadOnly(True)
        log.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 10px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 10pt;
            }}
        """)
        return log
    
    def _create_settings_tab(self) -> QWidget:
        """Create settings tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Coming soon message
        msg = QLabel("⚙️ Settings panel coming soon...")
        msg.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 12pt;")
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(msg)
        
        return widget
    
    def _on_mode_changed(self, index: int):
        """Handle mode change"""
        self.recording_mode = "browser" if index == 0 else "system"
        self._log(f"🔄 Switched to {'Browser Automation' if index == 0 else 'System Activity Monitor'} mode")
        
        # Update instructions tab focus
        if not self.is_recording:
            self.content_tabs.setCurrentIndex(0)  # Show instructions
    
    def _start_recording(self):
        """Start recording based on current mode"""
        try:
            if self.recording_mode == "browser":
                self._start_browser_recording()
            else:
                self._start_system_monitoring()
                
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Error",
                f"Failed to start recording:\n{str(e)}"
            )
            self._log(f"❌ Error: {str(e)}")
    
    def _start_browser_recording(self):
        """Start browser automation recording"""
        from automation.recorder import AutomationRecorder
        from pathlib import Path
        import json
        
        # Check if profile is selected
        if self.main_window and hasattr(self.main_window, 'profiles_table'):
            selected_items = self.main_window.profiles_table.selectedItems()
            if not selected_items:
                QMessageBox.warning(
                    self,
                    "⚠️ No Profile Selected",
                    "Please select a browser profile first!"
                )
                return
            
            row = selected_items[0].row()
            self.current_profile_id = int(self.main_window.profiles_table.item(row, 0).text())
        
        # Initialize recorder
        self.browser_recorder = AutomationRecorder()
        
        # Start recording
        driver = None
        if self.main_window and self.current_profile_id:
            driver = self.main_window.active_drivers.get(self.current_profile_id)
        
        if driver:
            self.browser_recorder.start_recording(driver)
            
            # Create recording file immediately
            recordings_dir = Path("examples/recordings/browser")
            recordings_dir.mkdir(parents=True, exist_ok=True)
            
            self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.current_recording_file = recordings_dir / f"recording_{self.session_id}.json"
            
            # Write initial empty recording
            initial_data = {
                "session_id": self.session_id,
                "mode": "browser",
                "start_time": datetime.now().isoformat(),
                "status": "recording",
                "profile_id": self.current_profile_id,
                "actions": []
            }
            
            with open(self.current_recording_file, "w", encoding="utf-8") as f:
                json.dump(initial_data, f, indent=2, ensure_ascii=False)
            
            self._log(f"🔴 Browser recording started!")
            self._log(f"📁 Recording file: {self.current_recording_file}")
            self._update_recording_state(True, "browser")
            self.recording_started.emit("browser")
            
            # Setup real-time action capture
            self._setup_browser_action_capture()
        else:
            QMessageBox.warning(
                self,
                "⚠️ No Active Browser",
                "Please launch a browser profile first!"
            )
    
    def _setup_browser_action_capture(self):
        """Setup timer to capture browser actions in real-time"""
        # Create timer to save actions periodically
        self.browser_save_timer = QTimer()
        self.browser_save_timer.timeout.connect(self._save_browser_actions)
        self.browser_save_timer.start(2000)  # Save every 2 seconds
    
    def _save_browser_actions(self):
        """Save browser actions to file in real-time"""
        if not self.browser_recorder or not self.current_recording_file:
            return
        
        try:
            import json
            
            # Get current actions (accessing internal property)
            actions = self.browser_recorder.actions
            
            # Update file
            data = {
                "session_id": self.session_id,
                "mode": "browser",
                "start_time": datetime.now().isoformat(),
                "status": "recording",
                "profile_id": self.current_profile_id,
                "total_actions": len(actions),
                "actions": [action.to_dict() for action in actions]
            }
            
            with open(self.current_recording_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            # Update counter
            self.activity_count = len(actions)
            self.activity_counter.setText(f"{len(actions)} actions")
            
        except Exception as e:
            self._log(f"⚠️ Error saving actions: {e}")
    
    def _start_system_monitoring(self):
        """Start system-wide activity monitoring"""
        from automation.live_activity_monitor import get_live_monitor
        from pathlib import Path
        import json
        
        # Initialize monitor
        self.system_monitor = get_live_monitor()
        
        # Start monitoring
        self.session_id = self.system_monitor.start_monitoring()
        
        # Create recording file immediately
        recordings_dir = Path("examples/recordings/system")
        recordings_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_recording_file = recordings_dir / f"recording_{self.session_id}.json"
        
        # Write initial empty recording
        initial_data = {
            "session_id": self.session_id,
            "mode": "system",
            "start_time": datetime.now().isoformat(),
            "status": "recording",
            "total_actions": 0,
            "actions": []
        }
        
        with open(self.current_recording_file, "w", encoding="utf-8") as f:
            json.dump(initial_data, f, indent=2, ensure_ascii=False)
        
        self._log(f"🔴 System monitoring started! Session: {self.session_id}")
        self._log(f"📁 Recording file: {self.current_recording_file}")
        self._update_recording_state(True, "system")
        self.recording_started.emit("system")
        
        # Start activity counter and save timer
        self.activity_timer = QTimer()
        self.activity_timer.timeout.connect(self._update_and_save_system_actions)
        self.activity_timer.start(2000)  # Update and save every 2 seconds
        
        QMessageBox.information(
            self,
            "✅ Monitoring Started",
            "System-wide activity monitoring started!\n\n"
            "All your keyboard, mouse, and window activities\n"
            "will be recorded and saved to:\n\n"
            f"{self.current_recording_file.name}\n\n"
            "Press STOP when finished."
        )
    
    def _stop_recording(self):
        """Stop recording based on current mode"""
        try:
            if self.recording_mode == "browser":
                self._stop_browser_recording()
            else:
                self._stop_system_monitoring()
                
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Error",
                f"Failed to stop recording:\n{str(e)}"
            )
            self._log(f"❌ Error: {str(e)}")
    
    def _stop_browser_recording(self):
        """Stop browser recording"""
        if self.browser_recorder:
            # Stop timer
            if hasattr(self, 'browser_save_timer'):
                self.browser_save_timer.stop()
            
            # Get final actions
            actions = self.browser_recorder.stop_recording()
            self._log(f"⏹️ Browser recording stopped! {len(actions)} actions recorded")
            
            # Finalize file
            if self.current_recording_file:
                import json
                
                final_data = {
                    "session_id": self.session_id,
                    "mode": "browser",
                    "start_time": datetime.now().isoformat(),
                    "end_time": datetime.now().isoformat(),
                    "status": "completed",
                    "profile_id": self.current_profile_id,
                    "total_actions": len(actions),
                    "actions": [action.to_dict() for action in actions]
                }
                
                with open(self.current_recording_file, "w", encoding="utf-8") as f:
                    json.dump(final_data, f, indent=2, ensure_ascii=False)
                
                self._log(f"💾 Saved to: {self.current_recording_file}")
                filepath = str(self.current_recording_file)
            else:
                # Fallback to old method
                from pathlib import Path
                import json
                recordings_dir = Path("examples/recordings/browser")
                recordings_dir.mkdir(parents=True, exist_ok=True)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filepath = recordings_dir / f"recording_{timestamp}.json"
                
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump([action.to_dict() for action in actions], f, indent=2, ensure_ascii=False)
                
                self._log(f"💾 Saved to: {filepath}")
                filepath = str(filepath)
            
            self._update_recording_state(False, "browser")
            self.recording_stopped.emit("browser", {"actions": actions, "count": len(actions)})
            self.recording_saved.emit(filepath)
            
            QMessageBox.information(
                self,
                "✅ Recording Saved",
                f"Recording saved successfully!\n\n"
                f"Actions: {len(actions)}\n"
                f"File: {self.current_recording_file.name if self.current_recording_file else 'recording.json'}"
            )
    
    def _stop_system_monitoring(self):
        """Stop system monitoring"""
        if self.system_monitor:
            if hasattr(self, 'activity_timer'):
                self.activity_timer.stop()
            
            # Get final data before stopping
            actions = self.system_monitor.get_actions()
            total = len(actions)
            
            # Stop monitoring (this creates its own file)
            result = self.system_monitor.stop_monitoring()
            
            # Finalize our tracking file
            if self.current_recording_file:
                import json
                
                final_data = {
                    "session_id": self.session_id,
                    "mode": "system",
                    "start_time": self.system_monitor.start_time.isoformat() if self.system_monitor.start_time else "",
                    "end_time": datetime.now().isoformat(),
                    "status": "completed",
                    "total_actions": total,
                    "actions": actions
                }
                
                with open(self.current_recording_file, "w", encoding="utf-8") as f:
                    json.dump(final_data, f, indent=2, ensure_ascii=False)
                
                filepath = str(self.current_recording_file)
            else:
                filepath = result.get("filepath", "")
            
            self._log(f"⏹️ System monitoring stopped! {total} actions recorded")
            self._log(f"💾 Saved to: {filepath}")
            
            self._update_recording_state(False, "system")
            self.recording_stopped.emit("system", {"total_actions": total, "filepath": filepath})
            
            if filepath:
                self.recording_saved.emit(filepath)
            
            QMessageBox.information(
                self,
                "✅ Recording Saved",
                f"System monitoring stopped and saved!\n\n"
                f"Total actions: {total}\n"
                f"File: {self.current_recording_file.name if self.current_recording_file else 'recording.json'}"
            )
    
    def _update_recording_state(self, is_recording: bool, mode: str):
        """Update UI state"""
        self.is_recording = is_recording
        
        if is_recording:
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.mode_combo.setEnabled(False)
            self.status_label.setText(f"🔴 Recording ({mode})")
            self.status_label.setStyleSheet(f"""
                background: {DANGER};
                color: white;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 10pt;
                font-weight: bold;
            """)
            self.content_tabs.setCurrentIndex(1)  # Show activity log
        else:
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.mode_combo.setEnabled(True)
            self.status_label.setText("⚪ Ready")
            self.status_label.setStyleSheet(f"""
                background: {BG_DARK};
                color: {TEXT_SECONDARY};
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 10pt;
                font-weight: bold;
            """)
            self.activity_count = 0
            self.activity_counter.setText("0 actions")
    
    def _update_and_save_system_actions(self):
        """Update counter and save system actions in real-time"""
        if not self.system_monitor or not self.is_recording:
            return
        
        try:
            import json
            
            # Get current status
            stats = self.system_monitor.get_status()
            total = stats.get("total_actions", 0)
            
            # Update counter
            self.activity_count = total
            self.activity_counter.setText(f"{total} actions")
            
            # Save to file
            if self.current_recording_file:
                actions = self.system_monitor.get_actions()
                
                data = {
                    "session_id": self.session_id,
                    "mode": "system",
                    "start_time": self.system_monitor.start_time.isoformat() if self.system_monitor.start_time else "",
                    "status": "recording",
                    "total_actions": total,
                    "actions": actions
                }
                
                with open(self.current_recording_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                    
        except Exception as e:
            self._log(f"⚠️ Error updating/saving: {e}")
    
    def _update_system_counter(self):
        """Update activity counter for system monitoring"""
        if self.system_monitor and self.is_recording:
            stats = self.system_monitor.get_status()
            total = stats.get("total_actions", 0)
            self.activity_count = total
            self.activity_counter.setText(f"{total} actions")
    
    def _log(self, message: str):
        """Add message to activity log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.activity_log.append(f"[{timestamp}] {message}")
        
        # Auto-scroll to bottom
        cursor = self.activity_log.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.activity_log.setTextCursor(cursor)
