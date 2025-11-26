"""
App Tracking Panel - Hiển thị các apps người dùng đã sử dụng trong session
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QListWidget, QListWidgetItem, QGroupBox, QPushButton,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from gui.styles import (
    PRIMARY, SUCCESS, DANGER, BG_DARK, BG_MEDIUM, CARD_BG,
    TEXT_PRIMARY, TEXT_SECONDARY, BORDER
)


class AppTrackingPanel(QWidget):
    """
    Panel showing apps user has interacted with during recording
    """
    
    app_selected = pyqtSignal(str)  # App name selected
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.apps_data = {}  # {app_name: {'nodes': [], 'count': 0}}
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # Header
        header = QLabel("📱 Applications Tracked")
        header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        header.setStyleSheet(f"color: {PRIMARY}; padding: 8px;")
        layout.addWidget(header)
        
        # Stats summary
        self.stats_label = QLabel("0 apps • 0 activities")
        self.stats_label.setStyleSheet(f"""
            color: {TEXT_SECONDARY};
            font-size: 10pt;
            padding: 4px 8px;
            background: {BG_DARK};
            border-radius: 4px;
        """)
        layout.addWidget(self.stats_label)
        
        # App list
        list_group = QGroupBox("Active Applications")
        list_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 12px;
                margin-top: 8px;
                font-weight: 600;
                color: {TEXT_PRIMARY};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
        """)
        
        list_layout = QVBoxLayout(list_group)
        
        self.app_list = QListWidget()
        self.app_list.setStyleSheet(f"""
            QListWidget {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 4px;
                font-size: 10pt;
            }}
            QListWidget::item {{
                padding: 10px;
                border-radius: 4px;
                margin: 2px;
            }}
            QListWidget::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
            QListWidget::item:hover {{
                background: {BG_MEDIUM};
            }}
        """)
        self.app_list.itemClicked.connect(self._on_app_selected)
        list_layout.addWidget(self.app_list)
        
        layout.addWidget(list_group, 1)
        
        # Actions
        actions_layout = QHBoxLayout()
        
        clear_btn = QPushButton("🗑️ Clear")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DANGER};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: #DC2626;
            }}
        """)
        clear_btn.clicked.connect(self.clear)
        actions_layout.addWidget(clear_btn)
        
        export_btn = QPushButton("📤 Export")
        export_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {SUCCESS};
            }}
        """)
        export_btn.clicked.connect(self._export_apps)
        actions_layout.addWidget(export_btn)
        
        layout.addLayout(actions_layout)
        
        # Info
        info = QLabel(
            "💡 Tips:\n"
            "• Click app to highlight its nodes\n"
            "• Shows activity count per app\n"
            "• Export for analysis"
        )
        info.setStyleSheet(f"""
            color: {TEXT_SECONDARY};
            font-size: 9pt;
            padding: 10px;
            background: {BG_DARK};
            border-radius: 6px;
            border: 1px solid {BORDER};
        """)
        info.setWordWrap(True)
        layout.addWidget(info)
    
    def add_app_activity(self, app_name: str, node=None):
        """Add activity for an app"""
        if not app_name:
            return
        
        # Initialize app data if new
        if app_name not in self.apps_data:
            self.apps_data[app_name] = {
                'nodes': [],
                'count': 0
            }
        
        # Update data
        self.apps_data[app_name]['count'] += 1
        if node:
            self.apps_data[app_name]['nodes'].append(node)
        
        # Update UI
        self._update_list()
        self._update_stats()
    
    def _update_list(self):
        """Update app list display"""
        self.app_list.clear()
        
        # Sort by activity count (descending)
        sorted_apps = sorted(
            self.apps_data.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )
        
        for app_name, data in sorted_apps:
            count = data['count']
            nodes = len(data['nodes'])
            
            # Create item text
            item_text = f"📱 {app_name}\n   {count} activities • {nodes} nodes"
            
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, app_name)
            
            self.app_list.addItem(item)
    
    def _update_stats(self):
        """Update stats label"""
        total_apps = len(self.apps_data)
        total_activities = sum(data['count'] for data in self.apps_data.values())
        
        self.stats_label.setText(f"{total_apps} apps • {total_activities} activities")
    
    def _on_app_selected(self, item):
        """Handle app selection"""
        app_name = item.data(Qt.ItemDataRole.UserRole)
        self.app_selected.emit(app_name)
        
        # Show info
        data = self.apps_data.get(app_name, {})
        print(f"📱 Selected app: {app_name}")
        print(f"   Activities: {data.get('count', 0)}")
        print(f"   Nodes: {len(data.get('nodes', []))}")
    
    def clear(self):
        """Clear all data"""
        self.apps_data = {}
        self.app_list.clear()
        self.stats_label.setText("0 apps • 0 activities")
    
    def _export_apps(self):
        """Export app tracking data"""
        import json
        from datetime import datetime
        from pathlib import Path
        
        # Create export data
        export_data = {
            'timestamp': datetime.now().isoformat(),
            'total_apps': len(self.apps_data),
            'apps': []
        }
        
        for app_name, data in self.apps_data.items():
            export_data['apps'].append({
                'name': app_name,
                'activity_count': data['count'],
                'node_count': len(data['nodes'])
            })
        
        # Save to file
        export_dir = Path("examples/recordings/app_tracking")
        export_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"app_tracking_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = export_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"📤 Exported app tracking to: {filepath}")
        
        # Show message
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(
            self,
            "Export Complete",
            f"App tracking data exported to:\n{filepath}"
        )
    
    def get_apps_summary(self) -> dict:
        """Get summary of tracked apps"""
        return {
            'total_apps': len(self.apps_data),
            'total_activities': sum(d['count'] for d in self.apps_data.values()),
            'apps': list(self.apps_data.keys())
        }
