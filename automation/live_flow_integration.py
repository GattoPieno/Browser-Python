"""
Live Flow Integration - Kết nối Live Recording với Flow Editor Canvas
Vẽ real-time các thao tác người dùng lên Canvas và cho phép edit trực tiếp
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path
import json

from PyQt6.QtCore import pyqtSignal
from gui.visual_flow_editor import FlowNode
from gui.enhanced_visual_flow import EnhancedFlowNode


from PyQt6.QtCore import QObject

class LiveFlowIntegration(QObject):
    # Only allow essential actions to be shown as nodes
    IMPORTANT_ACTIONS = {
        'start', 'START', 'open_url', 'OPEN_URL', 'mouse_click', 'MOUSE_CLICK', 'type_text', 'TYPE_TEXT', 'end', 'END', 'session_end', 'SESSION_END'
    }
    # Class-level constant for ignored actions (noise filtering)
    IGNORED_ACTIONS = {
        'mouse_move', 'mouse_release', 'monitoring_stopped', 'user_stopped_record',
        'system_monitor', 'activity_indicator', 'idle_monitor', 'recording_stopped',
        'recording_started', 'monitoring_started', 'monitoring_status', 'heartbeat',
        'noop', 'noise', 'background', 'system_event', 'window_monitor', 'app_monitor',
        'focus_monitor', 'unfocus_monitor', 'input_monitor', 'mouse_monitor', 'key_monitor',
        'app_idle', 'window_idle', 'user_idle', 'user_active', 'user_inactive', 'user_monitor',
        'session_monitor', 'session_status', 'session_heartbeat', 'session_ping', 'session_pong',
        'start_monitor', 'stop_monitor', 'start_indicator', 'stop_indicator', 'start_event', 'stop_event',
        'start_node', 'stop_node', 'start_flow', 'stop_flow', 'start_record', 'stop_record',
        'start_tracking', 'stop_tracking', 'tracking_event', 'tracking_status', 'tracking_heartbeat',
        'tracking_ping', 'tracking_pong', 'tracking_monitor', 'tracking_indicator', 'tracking_node',
        'tracking_flow', 'tracking_record', 'tracking_start', 'tracking_stop', 'tracking_idle',
        'tracking_active', 'tracking_inactive', 'tracking_user', 'tracking_session', 'tracking_app',
        'tracking_window', 'tracking_focus', 'tracking_unfocus', 'tracking_input', 'tracking_mouse',
        'tracking_key', 'tracking_system', 'tracking_background', 'tracking_noop', 'tracking_noise',
        'tracking_event', 'tracking_status', 'tracking_heartbeat', 'tracking_ping', 'tracking_pong',
        'window_change', 'WINDOW_CHANGE', 'app_switch', 'APP_SWITCH', 'open_app', 'OPEN_APP',
    }
    # Signals for UI updates
    activity_added = pyqtSignal(str, dict)  # activity_type, data
    node_created = pyqtSignal(object)  # FlowNode
    stats_updated = pyqtSignal(dict)  # statistics
    update_indicator = pyqtSignal(str, str)  # activity_type, app_name - NEW SIGNAL for thread-safe updates

    def _add_start_node(self):
        """Add a start node to the visual editor (no connection)"""
        node = self.visual_editor.add_node('START', 'Monitoring Started', self.next_x, self.next_y)
        node.params = {}
        node.activity_data = {}
        self.visual_editor.nodes.append(node)
        self.last_created_node = node
        self._advance_node_position()
        return node

    def _add_stop_node(self, data: Dict[str, Any]):
        """Add a stop node to the visual editor and connect from previous node"""
        node = self.visual_editor.add_node('STOP', 'Monitoring Stopped', self.next_x, self.next_y)
        node.params = data
        node.activity_data = data
        self.visual_editor.nodes.append(node)
        if hasattr(self, 'last_created_node') and self.last_created_node is not None and self.last_created_node != node:
            from gui.visual_flow_editor import Connection
            connection = Connection(self.last_created_node, node)
            self.visual_editor.scene.addItem(connection)
            self.visual_editor.connections.append(connection)
        self.last_created_node = node
        self._advance_node_position()
        return node

    def _advance_node_position(self):
        """Advance the next node position for layout"""
        self.next_y += self.row_height
        if self.next_y > self.nodes_per_column * self.row_height:
            self.next_y = 100
            self.next_x += self.column_width
    # Node mapping for all activity types
    node_mapping = {
        'key_press': ('KEY', lambda self, d: self._format_key_title(d)),
        'key_combo': ('KEY', lambda self, d: self._format_key_combo(d)),
        'mouse_click': ('MOUSE', lambda self, d: self._format_mouse_click(d)),
        'mouse_double_click': ('MOUSE', lambda self, d: self._format_mouse_double_click(d)),
        'mouse_scroll': ('MOUSE', lambda self, d: self._format_mouse_scroll(d)),
        'mouse_drag': ('MOUSE', lambda self, d: self._format_mouse_drag(d)),
        'window_change': ('WINDOW', lambda self, d: self._format_window_change(d)),
        'app_switch': ('APP', lambda self, d: self._format_app_switch(d)),
        'idle': ('SLEEP', lambda self, d: self._format_idle(d)),
        'wait': ('SLEEP', lambda self, d: self._format_idle(d)),
        'search': ('SEARCH', lambda self, d: self._format_grouped_input(d, is_search=True)),
        'input': ('INPUT', lambda self, d: self._format_grouped_input(d, is_search=False)),
        'open_app': ('APP', lambda self, d: self._format_open_app(d)),
        'open_url': ('URL', lambda self, d: self._format_open_url(d)),
        'session_end': ('END_USER', lambda self, d: '🔚 End User Session'),
    }
    def _format_grouped_input(self, data: dict, is_search=False) -> str:
        input_str = data.get('input', '')
        duration = data.get('duration', 0)
        app = self._get_app_from_data(data)
        window = data.get('window', '')
        label = '🔍 Search' if is_search else '⌨️ Input'
        # Truncate input for title if too long
        short_input = (input_str[:20] + '...') if len(input_str) > 20 else input_str
        title = f"{label}: '{short_input}'"
        if app:
            app_short = app.split('.')[0][:12] if '.' in app else app[:12]
            title += f" @{app_short}"
        if window and window != app:
            title += f" [{window}]"
        if duration:
            title += f"\n⏱️ {duration:.2f}s"
        return title

    def _format_open_app(self, data: dict) -> str:
        app_name = data.get('app_name') or data.get('app') or data.get('process') or 'Unknown App'
        app_path = data.get('app_path') or data.get('path') or data.get('exe_path') or ''
        window = data.get('window') or data.get('window_title') or ''
        user = data.get('user') or ''
        title = f"🚀 Open App: {app_name}"
        if app_path:
            title += f"\n📂 Path: {app_path}"
        if window:
            title += f"\n🪟 Window: {window}"
        if user:
            title += f"\n👤 User: {user}"
        return title

    def _format_open_url(self, data: dict) -> str:
        url = data.get('url', 'Unknown URL')
        app = data.get('app') or ''
        window = data.get('window') or ''
        title = f"🌐 Open URL: {url}"
        if url:
            title += f"\n🔗 URL: {url}"
        if app:
            title += f"\n📦 App: {app}"
        if window:
            title += f"\n🪟 Window: {window}"
        return title

    """
    Integration layer giữa Live Monitor và Visual Flow Editor
    Vẽ node real-time khi người dùng thực hiện thao tác
    """
    
    # Signals for UI updates
    activity_added = pyqtSignal(str, dict)  # activity_type, data
    node_created = pyqtSignal(object)  # FlowNode
    stats_updated = pyqtSignal(dict)  # statistics
    update_indicator = pyqtSignal(str, str)  # activity_type, app_name - NEW SIGNAL for thread-safe updates
    
    def __init__(self, visual_editor):
        """
        Args:
            visual_editor: Instance của VisualFlowEditor để vẽ nodes
        """
        super().__init__()
        
        self.visual_editor = visual_editor
        print("[DEBUG] Initializing LiveComputerMonitor...")
        from automation.live_computer_monitor import LiveComputerMonitor  # Add this import or adjust the path as needed
        self.monitor = LiveComputerMonitor(on_activity_callback=self._on_activity) # MODIFIED
        print(f"[DEBUG] Monitor initialized: {self.monitor}") 
         
        self.session_id = None
        self.recording_file = None
        self.recorded_activities = []
        self.all_activities = []
        
        # Enhanced visual components
        from gui.enhanced_visual_flow import AppGroupManager, ActivityIndicator
        self.app_group_manager = AppGroupManager(visual_editor.scene)
        self.activity_indicator = ActivityIndicator()
        
        # Connect signal to update indicator from main thread
        self.update_indicator.connect(self._update_indicator_safe)
        
        # Node positioning (now handled by AppGroupManager)
        self.next_x = 100
        self.next_y = 100
        self.column_width = 200
        self.row_height = 120
        self.current_column = 0
        self.nodes_per_column = 5
        
        # Activity filtering
        self.ignore_mouse_moves = True  # Too many events
        self.min_key_interval = 0.1  # seconds
        self.last_key_time = 0
        
        # Auto-connect settings
        self.auto_connect_nodes = True  # Automatically connect sequential nodes
        self.last_created_node = None  # Track last node for auto-connect
        
        # App tracking
        self.current_app = None
        self.app_nodes = {}  # Track nodes per app
        

        self._enable_live_drawing = True # Vẽ node real-time
        print("✅ LiveFlowIntegration initialized")
        print(f"📋 Visual Editor: {visual_editor}")
    
    def start_recording(self):
        """Bắt đầu recording và vẽ node real-time với visual enhancements"""
        print("\n🎬 START RECORDING - Live Flow Integration")

        # Generate session ID
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Create recording file immediately
        self._create_recording_file()

        # Reset positioning
        self.next_x = 100
        self.next_y = 100
        self.current_column = 0
        self.recorded_activities = []
        self.last_created_node = None
        self.current_app = None
        self.app_nodes = {}

        # Clear app group manager
        self.app_group_manager.clear()

        # Remove any existing Start/End/User Stopped Record nodes from previous sessions
        def is_not_start_end_user_stopped(n):
            t = getattr(n, 'node_type', None)
            title = getattr(n, 'title', '').lower()
            return t not in ('START', 'END') and 'user stopped record' not in title
        self.visual_editor.nodes = [n for n in self.visual_editor.nodes if is_not_start_end_user_stopped(n)]
        # Remove all connections as well
        if hasattr(self.visual_editor, 'connections'):
            self.visual_editor.connections = []
        if hasattr(self.visual_editor, 'scene'):
            self.visual_editor.scene.clear()

        # Add activity indicator to scene
        self.visual_editor.scene.addItem(self.activity_indicator)
        self.activity_indicator.setPos(10, 10)
        self.activity_indicator.setZValue(1000)  # Always on top

        # Always add a Start node as the first node, only if not present
        start_node = self.visual_editor.add_node('START', 'Start', self.next_x, self.next_y)
        self.visual_editor.nodes.insert(0, start_node)
        self.last_created_node = start_node
        self._advance_node_position()

        # Start monitoring
        print(f"[DEBUG] Attempting to start monitor: {self.monitor}")
        try:
            self.monitor.start()
            print("[DEBUG] Monitor start() called successfully.")
            if not getattr(self.monitor, 'is_monitoring', False):
                print("[ERROR] Monitor did not start. is_monitoring is False after start().")
            else:
                print("[DEBUG] Monitor is_monitoring = True.")
        except Exception as e:
            print(f"[ERROR] Exception when starting monitor: {e}")
            import traceback
            traceback.print_exc()

        print(f"✅ Recording started - Session: {self.session_id}")
        print(f"📁 Recording file: {self.recording_file}")
        print("💡 Thao tác của bạn sẽ xuất hiện trên canvas theo app!")

        return self.session_id
    
    def _update_indicator_safe(self, activity_type: str, app_name: str):
        """Thread-safe method to update activity indicator from main thread."""
        if self.activity_indicator:
            self.activity_indicator.update_activity(activity_type, app_name)
    
    def stop_recording(self):
        """Dừng recording và finalize file"""
        print("\n⏹️ STOP RECORDING - Live Flow Integration")

        # Remove any existing End/User Stopped Record nodes from previous session
        def is_not_end_user_stopped(n):
            t = getattr(n, 'node_type', None)
            title = getattr(n, 'title', '').lower()
            return t != 'END' and 'user stopped record' not in title
        self.visual_editor.nodes = [n for n in self.visual_editor.nodes if is_not_end_user_stopped(n)]

        # Always add an End node at the end, connected to the last node
        stop_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        end_title = 'End (User Stopped Record)'
        end_node = self.visual_editor.add_node('END', end_title, self.next_x, self.next_y)
        end_node.params = {'stop_time': stop_time}
        end_node.setToolTip(f"User stopped recording at: {stop_time}")
        self.visual_editor.nodes.append(end_node)
        # Connect previous node to End node if possible
        if self.last_created_node and self.last_created_node != end_node:
            from gui.visual_flow_editor import Connection
            connection = Connection(self.last_created_node, end_node)
            self.visual_editor.scene.addItem(connection)
            self.visual_editor.connections.append(connection)
            if hasattr(self.last_created_node, 'connections'):
                self.last_created_node.connections.append(connection)
        self.last_created_node = end_node
        self._advance_node_position()

        # Stop monitoring
        if hasattr(self.monitor, 'stop'):
            self.monitor.stop()
        else:
            print("[WARN] LiveComputerMonitor has no stop method.")
        # Remove activity indicator robustly
        try:
            if self.activity_indicator:
                # Only stop/remove if still in scene and not deleted
                if hasattr(self.activity_indicator, 'scene') and self.activity_indicator.scene() is not None:
                    self.activity_indicator.stop_animation()
                    self.visual_editor.scene.removeItem(self.activity_indicator)
                self.activity_indicator = None
        except Exception as e:
            print(f"[WARN] Could not remove ActivityIndicator: {e}")

        # Save final file
        self._save_recording_file(status="completed")

        # Get stats
        stats = self.monitor.get_stats()
        stats['session_id'] = self.session_id
        stats['total_nodes'] = len(self.recorded_activities)
        stats['total_apps'] = len(self.app_nodes)
        stats['apps'] = list(self.app_nodes.keys())

        print(f"✅ Recording stopped")
        print(f"📊 Total nodes created: {stats['total_nodes']}")
        print(f"📱 Total apps: {stats['total_apps']}")
        print(f"📁 Saved to: {self.recording_file}")

        return stats
    
    def _create_recording_file(self):
        """Tạo file recording ngay khi START"""
        # Create recordings directory
        recordings_dir = Path("examples/recordings/live_flow")
        recordings_dir.mkdir(parents=True, exist_ok=True)
        
        # Create file path
        filename = f"live_flow_{self.session_id}.json"
        self.recording_file = recordings_dir / filename
        
        # Create initial file structure
        data = {
            'session_id': self.session_id,
            'mode': 'live_flow',
            'start_time': datetime.now().isoformat(),
            'status': 'recording',
            'total_nodes': 0,
            'nodes': [],
            'connections': []
        }


            # Write to file
        with open(self.recording_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        print(f"📝 Created recording file: {self.recording_file}")
    
    def _save_recording_file(self, status="recording"):
        """Update recording file"""
        if not self.recording_file:
            return
        
        # Get current flow state from visual editor
        nodes_data = []
        for i, node in enumerate(self.visual_editor.nodes):
            nodes_data.append({
                'id': i,
                'type': node.node_type,
                'title': node.title,
                'x': node.pos().x(),
                'y': node.pos().y(),
                'params': node.params,
                'activity_data': getattr(node, 'activity_data', None)
            })
        
        # Get connections
        connections_data = []
        seen = set()
        for node in self.visual_editor.nodes:
            for conn in node.connections:
                if conn.start_node == node:
                    conn_id = (id(conn.start_node), id(conn.end_node))
                    if conn_id not in seen:
                        seen.add(conn_id)
                        connections_data.append({
                            'from': self.visual_editor.nodes.index(conn.start_node),
                            'to': self.visual_editor.nodes.index(conn.end_node)
                        })
        
        # Create data structure
        data = {
            'session_id': self.session_id,
            'mode': 'live_flow',
            'start_time': self.recorded_activities[0]['timestamp'] if self.recorded_activities else datetime.now().isoformat(),
            'status': status,
            'total_nodes': len(nodes_data),
            'total_connections': len(connections_data),
            'nodes': nodes_data,
            'connections': connections_data,
            'activities': self.recorded_activities
        }
        
        if status == "completed":
            data['end_time'] = datetime.now().isoformat()
        
        # Write to file
        with open(self.recording_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        print(f"💾 Updated recording file: {len(nodes_data)} nodes, {len(connections_data)} connections")
    
    def _on_activity(self, activity_type: str, data: Dict[str, Any]):
        """Handle activity and add to Flow Editor"""
        if not self._enable_live_drawing:
            return
        print(f"[DEBUG] Callback _on_activity fired: {activity_type} | Data: {data}")

        # Aggressive filtering of noise actions and non-important actions
        if activity_type in self.IGNORED_ACTIONS or activity_type.lower() not in {a.lower() for a in self.IMPORTANT_ACTIONS}:
            print(f"[DEBUG] Ignored noise/non-important action: {activity_type}")
            return

        node = None
        try:
            # Store activity for recording
            activity_record = {
                'type': activity_type,
                'data': data,
                'timestamp': datetime.now().isoformat(),
                'index': len(self.all_activities)
            }
            self.all_activities.append(activity_record)

            # Use generic node creation for all types (including grouped input/search)
            node = self._create_node_for_activity(activity_type, data)

            print(f"[DEBUG] ✅ Node add function finished for {activity_type}")

        except Exception as e:
            print(f"❌ Error adding activity node: {e}")
            import traceback
            traceback.print_exc()

        # Track node by app (only if node was created)
        if node is not None: # MODIFIED
            app_name = self._get_app_from_data(data)
            if app_name not in self.app_nodes:
                self.app_nodes[app_name] = []
            self.app_nodes[app_name].append(node)

            # Save activity
            self.recorded_activities.append({
                'type': activity_type,
                'data': data,
                'timestamp': datetime.now().isoformat(),
                'node_position': {'x': node.pos().x(), 'y': node.pos().y()},
                'app': app_name
            })

            # Update recording file
            self._save_recording_file()

            # Compose rich tooltip for all details
            tooltip_lines = []
            if hasattr(node, 'title'):
                tooltip_lines.append(str(node.title))
            for k, v in (getattr(node, 'params', {}) or {}).items():
                if k == 'duration':
                    tooltip_lines.append(f"⏱️ Duration: {v:.2f}s")
                else:
                    tooltip_lines.append(f"{k}: {v}")
            activity_data = getattr(node, 'activity_data', None)
            if activity_data:
                for k, v in activity_data.items():
                    if k not in node.params:
                        tooltip_lines.append(f"{k}: {v}")
            node.setToolTip('\n'.join(tooltip_lines))

            # Emit signals 
            self.activity_added.emit(activity_type, data)
            self.node_created.emit(node)
            print(f"✅ Node created at ({node.pos().x()}, {node.pos().y()})")
            self.node_created.emit(node)
            stats = self.monitor.get_stats() if hasattr(self.monitor, 'get_stats') else {}
            self.stats_updated.emit(stats)
            if app_name:
                print(f"   📱 App: {app_name}")
    
    from typing import Union
    def _create_node_for_activity(self, activity_type: str, evt: dict) -> Optional[Union[FlowNode, 'EnhancedFlowNode']]:
        print(f"[DEBUG] Creating node for event: {evt}")
        # Use node_mapping and formatting helpers for descriptive labels
        mapping = self.node_mapping.get(activity_type)
        if mapping:
            node_type, label_func = mapping
            try:
                title = label_func(self, evt)
            except Exception as ex:
                print(f"[WARN] Label formatting failed for {activity_type}: {ex}")
                title = f"[{activity_type}]"
        else:
            node_type = activity_type.upper()
            title = f"[{activity_type}]"

        details = {
            'app': evt.get('app'),
            'dom': evt.get('dom'),
            'pos': evt.get('pos'),
            'text': evt.get('text'),
            'keys': evt.get('keys'),
            'wait_before_ms': evt.get('wait_before_ms'),
            'duration_ms': evt.get('duration_ms'),
            'label': title,
        }
        app_name = evt.get('app',{}).get('exe') or evt.get('app',{}).get('title')
        # Special handling for session_end (end user) node: always at the end
        if activity_type == 'session_end':
            # Place far right and below last node
            if hasattr(self, 'last_created_node') and self.last_created_node is not None:
                last_pos = self.last_created_node.pos() if hasattr(self.last_created_node, 'pos') else (self.next_x, self.next_y)
                # Handle both QPointF and tuple
                if isinstance(last_pos, tuple) and len(last_pos) == 2:
                    x, y = last_pos
                else:
                    x, y = self.next_x, self.next_y
                position = (x + 200, y + 120)
            else:
                position = (self.next_x + 200, self.next_y + 120)
        elif app_name:
            position = self.app_group_manager.get_next_node_position(app_name)
            if not hasattr(self, '_app_headers'):
                self._app_headers = {}
            if app_name not in self._app_headers:
                from gui.enhanced_visual_flow import AppHeaderNode
                header_node = AppHeaderNode(app_name, int(position[0]), int(position[1]) - 40)
                self.visual_editor.scene.addItem(header_node)
                self._app_headers[app_name] = header_node
        else:
            position = self._get_next_position()
        try:
            node = EnhancedFlowNode(node_type, title, int(position[0]), int(position[1]), details)
            self.visual_editor.scene.addItem(node)
            self.visual_editor.nodes.append(node)
        except Exception as e:
            print(f"❌ EnhancedFlowNode failed: {e}, falling back to add_node")
            node = self.visual_editor.add_node(node_type, title, position[0], position[1])
        # Tooltip: show all details in a readable way
        tooltip_lines = [title, "---"]
        for k, v in evt.items():
            tooltip_lines.append(f"{k}: {v}")
        node.setToolTip('\n'.join(tooltip_lines))
        # For session_end, only connect from the last_created_node (not all nodes)
        if activity_type == 'session_end':
            if hasattr(self, 'last_created_node') and self.last_created_node is not None and self.last_created_node != node:
                from gui.visual_flow_editor import Connection
                connection = Connection(self.last_created_node, node)
                self.visual_editor.scene.addItem(connection)
                self.visual_editor.connections.append(connection)
                if hasattr(self.last_created_node, 'connections'):
                    self.last_created_node.connections.append(connection)
        else:
            if hasattr(self, 'last_created_node') and self.last_created_node is not None and self.last_created_node != node:
                from gui.visual_flow_editor import Connection
                connection = Connection(self.last_created_node, node)
                self.visual_editor.scene.addItem(connection)
                self.visual_editor.connections.append(connection)
                if hasattr(self.last_created_node, 'connections'):
                    self.last_created_node.connections.append(connection)
        # --- Begin node.params logic ---
        data = evt
        if data.get('window'):
            node.params['window'] = data['window']
        if activity_type == 'mouse_scroll':
            node.params['direction'] = data.get('direction', 'down')
            node.params['amount'] = data.get('delta', {})
        if activity_type == 'window_change':
            node.params['window_title'] = data.get('title', '')
            node.params['app_name'] = data.get('app', '')
        # Store original activity data
        node.params['label'] = title
        node.params['_activity_type'] = activity_type
        node.params['_timestamp'] = data.get('timestamp', datetime.now().isoformat())
        self.last_created_node = node
        print(f"[DEBUG] Node created: {title}")
        return node

    def _format_idle(self, data: dict) -> str:
        """Format title for idle/wait/waiting period."""
        duration = data.get('duration', 0)
        app = self._get_app_from_data(data)
        seconds = int(duration)
        if app:
            app_short = app.split('.')[0][:12] if '.' in app else app[:12]
            return f"⏳ Wait {seconds}s @{app_short}"
        return f"⏳ Wait {seconds}s"

    def _format_search(self, data: dict) -> str:
        """Format title for search action (placeholder)."""
        query = data.get('query', '...')
        app = self._get_app_from_data(data)
        if app:
            app_short = app.split('.')[0][:12] if '.' in app else app[:12]
            return f"🔍 Search: {query} @{app_short}"
        return f"🔍 Search: {query}"
        
        mapping = node_mapping.get(activity_type)
        if not mapping:
            print(f"⚠️ No mapping for activity: {activity_type}")
            return None
        
        node_type, title_formatter = mapping
        
        # Format title
        try:
            title = title_formatter(data)
        except Exception as e:
            print(f"[DEBUG] Creating node for event: {evt}")
            """
            Create node for event, always showing app, url, text, key, click, wait, etc. in label and tooltip.
            """
            def to_label(e):
                app = e.get('app', {})
                app_str = f"App: {app.get('exe','')}" if app.get('exe') else ''
                url = e.get('dom', {}).get('url', '') # MODIFIED
                url_str = f"URL: {url}" if url else ''
                event_type = e.get('type', e.get('event_type', ''))
                if event_type == 'app_open':
                    return f"[Open App]\n{app_str}"
                elif event_type == 'goto':
                    return f"[Go to URL]\n{url_str} text','')}}\"\n{url_str}\n{app_str}"
                elif event_type == 'key_press':
                    key = e.get('keys',{}).get('key') if isinstance(e.get('keys'),dict) else (e.get('keys') or [''])[0] if e.get('keys') else ''
                    return f"[Press]\nKey: {key}"
                elif event_type == 'wait':
                    dur = e.get('duration_ms', 0)
                    return f"[Wait] {(dur/1000):.1f}s"
                else:
                    return f"[{event_type}]\n{url_str}\n{app_str}"

            title = to_label(evt)
            details = {
                'app': evt.get('app'),
                'dom': evt.get('dom'),
                'pos': evt.get('pos'),
                'text': evt.get('text'),
                'keys': evt.get('keys'),
                'wait_before_ms': evt.get('wait_before_ms'),
                'duration_ms': evt.get('duration_ms'),
            }
            app_name = evt.get('app',{}).get('exe') or evt.get('app',{}).get('title')
            if app_name:
                position = self.app_group_manager.get_next_node_position(app_name)
                if not hasattr(self, '_app_headers'):
                    self._app_headers = {}
                if app_name not in self._app_headers:
                    from gui.enhanced_visual_flow import AppHeaderNode
                    header_node = AppHeaderNode(app_name, int(position[0]), int(position[1]) - 40)
                    self.visual_editor.scene.addItem(header_node)
                    self._app_headers[app_name] = header_node
            else:
                position = self._get_next_position()
            node_type = evt.get('type', evt.get('event_type', 'GENERIC')).upper()
            try:
                node = EnhancedFlowNode(node_type, title, int(position[0]), int(position[1]), details)
                self.visual_editor.scene.addItem(node)
                self.visual_editor.nodes.append(node)
            except Exception as e:
                print(f"❌ EnhancedFlowNode failed: {e}, falling back to add_node")
                node = self.visual_editor.add_node(node_type, title, position[0], position[1])
            tooltip_lines = [title]
            for k,v in evt.items():
                tooltip_lines.append(f"{k}: {v}")
            node.setToolTip('\n'.join(tooltip_lines))
            if hasattr(self, 'last_created_node') and self.last_created_node is not None and self.last_created_node != node:
                from gui.visual_flow_editor import Connection
                connection = Connection(self.last_created_node, node)
                self.visual_editor.scene.addItem(connection)
                self.visual_editor.connections.append(connection)
                if hasattr(self.last_created_node, 'connections'):
                    self.last_created_node.connections.append(connection)
            # --- Begin node.params logic ---
            data = evt
            if data.get('window'):
                node.params['window'] = data['window']
            if activity_type == 'mouse_scroll':
                node.params['direction'] = data.get('direction', 'down')
                node.params['amount'] = data.get('delta', {})
            if activity_type == 'window_change':
                node.params['window_title'] = data.get('title', '')
                node.params['app_name'] = data.get('app', '')
            # Store original activity data
            node.params['_activity_type'] = activity_type
            from datetime import datetime
            node.params['_timestamp'] = data.get('timestamp', datetime.now().isoformat())
            # --- End node.params logic ---
            self.last_created_node = node
            return node
    
    def _get_next_position(self) -> tuple[float, float]:
        """
        Calculate next node position
        Arranges nodes in columns to avoid overlap
        """
        x = self.next_x + (self.current_column * self.column_width)
        y = self.next_y
        
        # Move to next row
        self.next_y += self.row_height
        
        # Check if need to move to next column
        if self.next_y > (self.nodes_per_column * self.row_height):
            self.next_y = 100
            self.current_column += 1
        
        return (x, y)
    
    def clear_activities(self):
        """Clear all recorded activities and nodes"""
        # Prevent clearing while monitoring is active
        if hasattr(self, 'monitor') and getattr(self.monitor, 'is_monitoring', False):
            print("[WARN] Cannot clear activities while monitoring is active. Please stop monitoring first.")
            try:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.warning(None, "Cannot Clear While Monitoring", "Please stop monitoring before clearing the canvas.")
            except Exception:
                pass
            return
        self.recorded_activities = []
        self.next_x = 100
        self.next_y = 100
        self.current_column = 0

        # Clear canvas
        if hasattr(self.visual_editor, 'clear_flow'):
            self.visual_editor.clear_flow(confirm=False)

        print("🗑️ Activities cleared")
    
    def get_recording_file_path(self) -> Optional[str]:
        """Get current recording file path"""
        if self.recording_file:
            return str(self.recording_file.absolute())
        return None
    
    def enable_live_drawing(self):
        """Enable real-time drawing of nodes"""
        self._enable_live_drawing = True
        print("🎨 Live drawing enabled")

    def disable_live_drawing(self):
        """Disable real-time drawing of nodes"""
        self._enable_live_drawing = False
        print("🎨 Live drawing disabled")
    
    def _connect_nodes(self, start_node, end_node):
        """Auto-connect two nodes"""
        from gui.visual_flow_editor import Connection
        
        try:
            # Create connection
            connection = Connection(start_node, end_node, is_from_output=True)
            
            # Add to scene
            self.visual_editor.scene.addItem(connection)
            
            # Add to connections list
            if not hasattr(self.visual_editor, 'connections'):
                self.visual_editor.connections = []
            self.visual_editor.connections.append(connection)
            
            print(f"🔗 Auto-connected: {start_node.title} → {end_node.title}")
            
        except Exception as e:
            print(f"❌ Error connecting nodes: {e}")
    
    def _get_app_from_data(self, data: dict) -> Optional[str]:
        """Extract app name from activity data"""
        # Check window data
        if 'window' in data:
            window = data['window']
            if isinstance(window, dict):
                return window.get('app', window.get('title', ''))
        
        # Check direct app field
        if 'app' in data:
            return data['app']
        
        # Check title field
        if 'title' in data:
            return data['title']
        
        return self.current_app  # Fallback to current app

    def _handle_app_change(self, data: dict):
        """Handle application switch"""
        new_app = data.get('app', data.get('title', ''))
        
        if new_app and new_app != self.current_app:
            self.current_app = new_app
            print(f"📱 App switched to: {new_app}")
    
    def _format_key_combo(self, data: dict) -> str:
        """Format key combination title"""
        keys = data.get('keys', 'Keys')
        app = self._get_app_from_data(data)
        if app:
            app_short = app.split('.')[0][:10] if '.' in app else app[:10]
            return f"⌨️ {keys} [{app_short}]"
        return f"⌨️ {keys}"
    
    def _format_mouse_click(self, data: dict) -> str:
        """Format mouse click title with app context"""
        button = data.get('button', 'Left')
        app = self._get_app_from_data(data)
        
        # Get position info
        pos = data.get('position', {})
        x, y = pos.get('x', '?'), pos.get('y', '?')
        
        if app:
            app_short = app.split('.')[0][:12] if '.' in app else app[:12]
            return f"👆 {button} ({x},{y}) @{app_short}"
        return f"👆 {button} Click ({x},{y})"
    
    def _format_mouse_double_click(self, data: dict) -> str:
        """Format double-click title"""
        app = self._get_app_from_data(data)
        pos = data.get('position', {})
        x, y = pos.get('x', '?'), pos.get('y', '?')
        
        if app:
            app_short = app.split('.')[0][:12] if '.' in app else app[:12]
            return f"👆👆 Double ({x},{y}) @{app_short}"
        return f"👆👆 Double Click ({x},{y})"
    
    def _format_mouse_scroll(self, data: dict) -> str:
        """Format scroll title with direction and app"""
        direction = data.get('direction', 'down')
        app = self._get_app_from_data(data)
        
        # Get scroll amount
        delta = data.get('delta', {})
        amount = delta.get('y', 0) or delta.get('x', 0)
        
        if app:
            app_short = app.split('.')[0][:12] if '.' in app else app[:12]
            return f"📜 {direction.title()} {amount:+d} @{app_short}"
        return f"📜 Scroll {direction.title()}"
    
    def _format_mouse_drag(self, data: dict) -> str:
        """Format drag title"""
        app = self._get_app_from_data(data)
        
        # Get drag coordinates if available
        start = data.get('start', {})
        end = data.get('end', {})
        
        if start and end:
            sx, sy = start.get('x', '?'), start.get('y', '?')
            ex, ey = end.get('x', '?'), end.get('y', '?')
            drag_info = f"({sx},{sy})→({ex},{ey})"
        else:
            drag_info = "Drag"
        
        if app:
            app_short = app.split('.')[0][:10] if '.' in app else app[:10]
            return f"✊ {drag_info} @{app_short}"
        return f"✊ {drag_info}"
    
    def _format_window_change(self, data: dict) -> str:
        """Format window change with full details"""
        title = data.get('title', 'Window')
        app = data.get('app', '')
        
        # Shorten title if too long
        if len(title) > 30:
            title = title[:27] + "..."
        
        if app:
            app_short = app.split('.')[0][:12] if '.' in app else app[:12]
            return f"🪟 {title} [{app_short}]"
        return f"🪟 {title}"
    
    def _format_app_switch(self, data: dict) -> str:
        """Format app switch"""
        app = data.get('app', 'App')
        from_app = data.get('from_app', '')
        
        # Shorten app names
        app_short = app.split('.')[0][:15] if '.' in app else app[:15]
        
        if from_app:
            from_short = from_app.split('.')[0][:12] if '.' in from_app else from_app[:12]
            return f"🔄 {from_short} → {app_short}"
        return f"🔄 Switch to {app_short}"
