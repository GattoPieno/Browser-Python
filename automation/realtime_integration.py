"""
Real-time Recorder Integration
Connects WebSocket server with PyQt6 GUI for live flow updates
"""
import asyncio
import json
from typing import Callable, Optional
from PyQt6.QtCore import QObject, pyqtSignal, QThread
import websockets


class WebSocketClient(QObject):
    """Qt WebSocket client for receiving real-time actions"""
    
    action_received = pyqtSignal(dict)  # Emits when action is received
    connection_status = pyqtSignal(bool)  # Emits connection status
    error_occurred = pyqtSignal(str)  # Emits errors
    
    def __init__(self, url: str = "ws://localhost:3001"):  # PATCH: default to Electron port
        super().__init__()
        self.url = url
        self.ws = None
        self.is_connected = False
        self.should_run = True
        
    async def connect(self):
        """Connect to WebSocket server"""
        try:
            async with websockets.connect(self.url) as websocket:
                self.ws = websocket
                self.is_connected = True
                self.connection_status.emit(True)
                print(f"✅ Connected to {self.url}")
                
                # Listen for messages
                async for message in websocket:
                    if not self.should_run:
                        break
                    
                    try:
                        data = json.loads(message)
                        
                        if data.get("type") == "action":
                            # Emit action to GUI
                            self.action_received.emit(data.get("data", {}))
                        
                        elif data.get("type") == "history":
                            # Load action history
                            for action in data.get("actions", []):
                                self.action_received.emit(action)
                    
                    except json.JSONDecodeError as e:
                        self.error_occurred.emit(f"Invalid JSON: {e}")
                    except Exception as e:
                        self.error_occurred.emit(f"Error processing message: {e}")
        
        except Exception as e:
            self.is_connected = False
            self.connection_status.emit(False)
            self.error_occurred.emit(f"Connection error: {e}")
            print(f"❌ WebSocket error: {e}")
    
    def disconnect(self):
        """Disconnect from WebSocket server"""
        self.should_run = False
        if self.ws:
            asyncio.create_task(self.ws.close())
        self.is_connected = False
        self.connection_status.emit(False)


class RealtimeRecorderThread(QThread):
    """Thread for running WebSocket client"""
    
    def __init__(self, client: WebSocketClient):
        super().__init__()
        self.client = client
        
    def run(self):
        """Run WebSocket client in thread"""
        asyncio.run(self.client.connect())


class RealtimeRecorderIntegration:
    """
    Integration layer between WebSocket and Flow Editor
    Converts real-time actions to flow nodes
    """
    
    def __init__(self, flow_editor=None):
        self.flow_editor = flow_editor
        # PATCH: allow override of WebSocket URL via env or param
        import os
        ws_url = os.environ.get("RECORDER_WS_URL", "ws://localhost:3001")
        self.client = WebSocketClient(url=ws_url)
        self.thread = RealtimeRecorderThread(self.client)
        self.action_callbacks = []
        
        # Connect signals
        self.client.action_received.connect(self._on_action_received)
        self.client.connection_status.connect(self._on_connection_status)
        self.client.error_occurred.connect(self._on_error)
        
    def set_flow_editor(self, flow_editor):
        """Set flow editor instance"""
        self.flow_editor = flow_editor
        
    def add_action_callback(self, callback: Callable):
        """Add callback for action received"""
        self.action_callbacks.append(callback)
        
    def start(self):
        """Start real-time recording integration"""
        print("🚀 Starting real-time recorder integration...")
        self.thread.start()
        
    def stop(self):
        """Stop real-time recording integration"""
        print("⏹️ Stopping real-time recorder integration...")
        self.client.disconnect()
        self.thread.quit()
        self.thread.wait()
        
    def _on_action_received(self, action_data: dict):
        """Handle received action"""
        print(f"📝 Action received: {action_data.get('action_type')} - XPath: {action_data.get('xpath', 'N/A')}")
        
        # Convert to flow node
        if self.flow_editor:
            self._add_action_to_flow(action_data)
        
        # Call callbacks
        for callback in self.action_callbacks:
            try:
                callback(action_data)
            except Exception as e:
                print(f"❌ Callback error: {e}")
    
    def _on_connection_status(self, connected: bool):
        """Handle connection status change"""
        status = "connected" if connected else "disconnected"
        print(f"🔌 WebSocket {status}")
    
    def _on_error(self, error_msg: str):
        """Handle error"""
        print(f"❌ WebSocket error: {error_msg}")
    
    def _add_action_to_flow(self, action_data: dict):
        """Add action to flow editor as node"""
        try:
            action_type = action_data.get('action_type')
            
            # Map action types to flow node types
            node_config = self._create_node_config(action_data)
            
            # Add node to flow editor
            if hasattr(self.flow_editor, 'add_node_from_action'):
                self.flow_editor.add_node_from_action(node_config)
            elif hasattr(self.flow_editor, 'visual_editor'):
                # For unified flow editor
                self.flow_editor.visual_editor.add_node_from_action(node_config)
            
            print(f"✅ Node added to flow: {action_type}")
            
        except Exception as e:
            print(f"❌ Error adding to flow: {e}")
    
    def _create_node_config(self, action_data: dict) -> dict:
        """Create flow node configuration from action data"""
        action_type = action_data.get('action_type')
        value = action_data.get('value', '')
        element_text = action_data.get('element_text', '')
        
        # Base config
        # Base config
        config = {
            'type': action_type,
            'xpath': action_data.get('xpath'),
            'selector': action_data.get('selector'),
            'url': action_data.get('url'),
            'metadata': {
                'attributes': action_data.get('attributes', {}),
                'tag_name': action_data.get('tag_name'),
                'page_title': action_data.get('page_title')
            }
        }
        
        # Add type-specific properties
        if action_type == 'click':
            config.update({
                'label': f"Click: {element_text[:30] if element_text else action_data.get('xpath', '')}",
                'element_text': element_text,
            })
        
        elif action_type == 'input':
            config.update({
                'label': f"Type: {value[:30] if value else action_data.get('xpath', '')}",
                'value': value
            })
        
        elif action_type == 'select':
            config.update({
                'label': f"Select: {action_data.get('selected_text', value)}",
                'value': value,
                'selected_text': action_data.get('selected_text')
            })
        
        elif action_type == 'navigate':
            config.update({
                'label': f"Navigate: {action_data.get('from_url', '')}",
                'from_url': action_data.get('from_url')
            })
        
        return config


# Global integration instance
_integration_instance: Optional[RealtimeRecorderIntegration] = None


def get_integration(flow_editor=None) -> RealtimeRecorderIntegration:
    """Get or create integration instance"""
    global _integration_instance
    if _integration_instance is None:
        _integration_instance = RealtimeRecorderIntegration(flow_editor)
    elif flow_editor is not None:
        _integration_instance.set_flow_editor(flow_editor)
    return _integration_instance


def start_realtime_recording(flow_editor=None):
    """Start real-time recording integration"""
    integration = get_integration(flow_editor)
    integration.start()
    return integration


def stop_realtime_recording():
    """Stop real-time recording integration"""
    global _integration_instance
    if _integration_instance:
        _integration_instance.stop()
