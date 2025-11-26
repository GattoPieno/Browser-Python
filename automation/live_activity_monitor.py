"""
Live Activity Monitor - Real-time System Activity Recording with Flow Integration
Ghi lại TẤT CẢ hoạt động và hiển thị real-time trên Flow Editor
"""
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path
import threading
import queue
import asyncio
import websockets

try:
    from pynput import keyboard, mouse
    from pynput.keyboard import Key, KeyCode
    PYNPUT_AVAILABLE = True
except ImportError:
    print("❌ Missing pynput. Install: pip install pynput")
    keyboard = mouse = None  # type: ignore
    Key = KeyCode = type(None)  # type: ignore
    PYNPUT_AVAILABLE = False

try:
    import pygetwindow as gw  # type: ignore
except ImportError:
    gw = None

try:
    from PIL import ImageGrab  # type: ignore
except ImportError:
    ImageGrab = None


class LiveActivityMonitor:
    """
    Live Activity Monitor - Ghi và broadcast real-time activities
    Tích hợp với Flow Editor để hiển thị trực tiếp
    """
    
    def __init__(self):
        self.is_monitoring = False
        self.actions: List[Dict[str, Any]] = []
        self.action_queue = queue.Queue()
        
        # Listeners
        self.keyboard_listener: Any = None
        self.mouse_listener: Any = None
        
        # Text buffer
        self.text_buffer = ""
        self.last_key_time = 0
        self.text_flush_delay = 1.5  # seconds
        
        # Mouse tracking
        self.last_mouse_pos = (0, 0)
        self.mouse_move_threshold = 100
        
        # Callbacks for real-time updates
        self.on_action_callbacks: List[Callable] = []
        
        # Session info
        self.session_id = None
        self.start_time = None
        
        # Processing thread
        self.processor_thread = None
        
        # Screenshot settings
        self.screenshot_enabled = True
        self.screenshot_interval = 30
        self.screenshot_thread = None

        # WebSocket client for real-time broadcast
        self.ws_url = "ws://localhost:8000/ws"
        self.ws_loop = None
        self.ws_thread = None
        self.ws_connected = False
        self._ws_send_queue = queue.Queue()
        self._ws_stop_event = threading.Event()
        self._ws_ready_event = threading.Event()
        
    def add_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """Add callback để nhận real-time actions"""
        self.on_action_callbacks.append(callback)
    
    def remove_callback(self, callback: Callable):
        """Remove callback"""
        if callback in self.on_action_callbacks:
            self.on_action_callbacks.remove(callback)
    
    def start_ws_client(self):
        if self.ws_thread and self.ws_thread.is_alive():
            return
        self._ws_stop_event.clear()
        self.ws_thread = threading.Thread(target=self._ws_client_thread, daemon=True)
        self.ws_thread.start()
        self._ws_ready_event.wait(timeout=5)

    def stop_ws_client(self):
        self._ws_stop_event.set()
        if self.ws_thread:
            self.ws_thread.join(timeout=2)
        self.ws_connected = False

    def _ws_client_thread(self):
        self.ws_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.ws_loop)
        self.ws_loop.run_until_complete(self._ws_client_main())

    async def _ws_client_main(self):
        try:
            async with websockets.connect(self.ws_url) as ws:
                self.ws_connected = True
                self._ws_ready_event.set()
                while not self._ws_stop_event.is_set():
                    try:
                        action = self._ws_send_queue.get(timeout=0.2)
                        msg = {"type": "action", "data": action}
                        await ws.send(json.dumps(msg))
                    except queue.Empty:
                        continue
        except Exception as e:
            print(f"[LiveActivityMonitor] WebSocket error: {e}")
        finally:
            self.ws_connected = False
            self._ws_ready_event.set()

    def start_monitoring(self) -> str:
        """Bắt đầu monitor tất cả hoạt động"""
        if self.is_monitoring:
            return self.session_id or ""
        
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.start_time = datetime.now()
        self.is_monitoring = True
        self.actions = []
        
        print(f"🔴 Live monitoring started: {self.session_id}")
        
        # Start keyboard listener
        if keyboard:
            self.keyboard_listener = keyboard.Listener(
                on_press=self._on_key_press,
                on_release=self._on_key_release
            )
            self.keyboard_listener.start()
        
        # Start mouse listener
        if mouse:
            self.mouse_listener = mouse.Listener(
                on_move=self._on_mouse_move,
                on_click=self._on_mouse_click,
                on_scroll=self._on_mouse_scroll
            )
            self.mouse_listener.start()
        
        # Start action processor
        self.processor_thread = threading.Thread(
            target=self._process_action_queue, 
            daemon=True
        )
        self.processor_thread.start()
        
        # Start screenshot thread if enabled
        if self.screenshot_enabled and ImageGrab:
            self.screenshot_thread = threading.Thread(
                target=self._screenshot_loop,
                daemon=True
            )
            self.screenshot_thread.start()
        
        # Start WebSocket client for real-time broadcast
        self.start_ws_client()
        
        # Emit start action
        self._emit_action({
            "type": "session_start",
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "active_window": self._get_active_window()
        })
        
        return self.session_id
    
    def stop_monitoring(self) -> Dict[str, Any]:
        """Dừng monitoring"""
        if not self.is_monitoring:
            return {}
        
        self.is_monitoring = False
        
        # Stop listeners
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
        
        # Flush text buffer
        if self.text_buffer:
            self._flush_text_buffer()
        
        # Emit stop action
        self._emit_action({
            "type": "session_end",
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "total_actions": len(self.actions)
        })
        
        # Wait for queue
        self.action_queue.join()
        
        # Stop WebSocket client
        self.stop_ws_client()
        
        print(f"⏹️ Live monitoring stopped: {self.session_id}")
        print(f"📊 Total actions: {len(self.actions)}")
        
        return {
            "session_id": self.session_id,
            "total_actions": len(self.actions),
            "duration": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        }
    
    def _on_key_press(self, key):
        """Handle keyboard press"""
        if not self.is_monitoring:
            return
        
        try:
            # Regular character
            if hasattr(key, 'char') and key.char is not None:
                self.text_buffer += key.char
                self.last_key_time = time.time()
            else:
                # Special key - flush buffer first
                if self.text_buffer:
                    self._flush_text_buffer()
                
                key_name = self._get_key_name(key)
                self.action_queue.put({
                    "type": "key_press",
                    "key": key_name,
                    "timestamp": datetime.now().isoformat(),
                    "active_window": self._get_active_window()
                })
        except Exception as e:
            print(f"❌ Key press error: {e}")
    
    def _on_key_release(self, key):
        """Handle keyboard release"""
        if not self.is_monitoring:
            return
        
        # Auto-flush text buffer after delay
        if self.text_buffer and self.last_key_time:
            if time.time() - self.last_key_time > self.text_flush_delay:
                self._flush_text_buffer()
    
    def _flush_text_buffer(self):
        """Flush accumulated text to action queue"""
        if not self.text_buffer:
            return
        
        self.action_queue.put({
            "type": "text_input",
            "text": self.text_buffer,
            "length": len(self.text_buffer),
            "timestamp": datetime.now().isoformat(),
            "active_window": self._get_active_window()
        })
        
        self.text_buffer = ""
        self.last_key_time = 0
    
    def _on_mouse_move(self, x, y):
        """Handle mouse movement"""
        if not self.is_monitoring:
            return
        
        dx = abs(x - self.last_mouse_pos[0])
        dy = abs(y - self.last_mouse_pos[1])
        
        if dx > self.mouse_move_threshold or dy > self.mouse_move_threshold:
            self.action_queue.put({
                "type": "mouse_move",
                "x": x,
                "y": y,
                "timestamp": datetime.now().isoformat()
            })
            self.last_mouse_pos = (x, y)
    
    def _on_mouse_click(self, x, y, button, pressed):
        """Handle mouse click"""
        if not self.is_monitoring or not pressed:
            return
        
        self.action_queue.put({
            "type": "mouse_click",
            "x": x,
            "y": y,
            "button": str(button).replace("Button.", ""),
            "timestamp": datetime.now().isoformat(),
            "active_window": self._get_active_window()
        })
    
    def _on_mouse_scroll(self, x, y, dx, dy):
        """Handle mouse scroll"""
        if not self.is_monitoring:
            return
        
        self.action_queue.put({
            "type": "mouse_scroll",
            "x": x,
            "y": y,
            "dx": dx,
            "dy": dy,
            "direction": "up" if dy > 0 else "down",
            "timestamp": datetime.now().isoformat()
        })
    
    def _screenshot_loop(self):
        """Take periodic screenshots"""
        while self.is_monitoring:
            try:
                if ImageGrab:
                    # Create screenshots dir
                    screenshots_dir = Path("logs/system_recordings/screenshots")
                    screenshots_dir.mkdir(parents=True, exist_ok=True)
                    
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    screenshot_path = screenshots_dir / f"screen_{timestamp}.png"
                    
                    screenshot = ImageGrab.grab()
                    # Resize to save space (optional)
                    screenshot = screenshot.resize(
                        (screenshot.width // 2, screenshot.height // 2)
                    )
                    screenshot.save(screenshot_path, optimize=True, quality=85)
                    
                    self.action_queue.put({
                        "type": "screenshot",
                        "path": str(screenshot_path),
                        "timestamp": datetime.now().isoformat()
                    })
            except Exception as e:
                print(f"❌ Screenshot error: {e}")
            
            time.sleep(self.screenshot_interval)
    
    def _process_action_queue(self):
        """Process actions from queue"""
        while self.is_monitoring or not self.action_queue.empty():
            try:
                action = self.action_queue.get(timeout=1)
                self._emit_action(action)
                self.action_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ Process error: {e}")
    
    def _emit_action(self, action: Dict[str, Any]):
        """Emit action to all callbacks and store"""
        # Ensure action['data'] exists and has 'label' for React Flow
        if 'data' not in action or not isinstance(action['data'], dict):
            action['data'] = {}
        if 'label' not in action['data']:
            # Try to get label from common fields
            label = action.get('label') or action['data'].get('title') or action.get('title')
            if not label and 'params' in action and isinstance(action['params'], dict):
                label = action['params'].get('label')
            if label:
                action['data']['label'] = label
        self.actions.append(action)

        # Call all registered callbacks (Flow Editor, UI, etc.)
        for callback in self.on_action_callbacks:
            try:
                callback(action)
            except Exception as e:
                print(f"❌ Callback error: {e}")

        # Send to WebSocket server for real-time UI
        try:
            if self.ws_connected:
                self._ws_send_queue.put_nowait(action)
        except Exception as e:
            print(f"[LiveActivityMonitor] Failed to queue action for WebSocket: {e}")
    
    def _get_active_window(self) -> Dict[str, str]:
        """Get active window info"""
        try:
            if gw:
                active = gw.getActiveWindow()
                if active:
                    return {
                        "title": active.title,
                        "app": active.title.split(" - ")[-1] if " - " in active.title else active.title
                    }
        except Exception:
            pass
        return {"title": "Unknown", "app": "Unknown"}
    
    def _get_key_name(self, key) -> str:
        """Get readable key name"""
        try:
            if isinstance(key, KeyCode):
                return key.char if key.char else str(key)
            elif isinstance(key, Key):
                return key.name
            return str(key)
        except:
            return "unknown"
    
    def get_actions(self) -> List[Dict[str, Any]]:
        """Get all recorded actions"""
        return self.actions.copy()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status"""
        return {
            "is_monitoring": self.is_monitoring,
            "session_id": self.session_id,
            "total_actions": len(self.actions),
            "duration": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        }
    
    def save_to_file(self, filepath: Optional[str] = None) -> str:
        """Save actions to JSON file"""
        if not filepath:
            output_dir = Path("logs/system_recordings")
            output_dir.mkdir(parents=True, exist_ok=True)
            filepath = str(output_dir / f"recording_{self.session_id}.json")
        
        data = {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": datetime.now().isoformat(),
            "total_actions": len(self.actions),
            "actions": self.actions
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved to: {filepath}")
        return filepath


# Singleton instance
_monitor_instance: Optional[LiveActivityMonitor] = None


def get_live_monitor() -> LiveActivityMonitor:
    """Get or create monitor instance"""
    global _monitor_instance
    if _monitor_instance is None:
        _monitor_instance = LiveActivityMonitor()
    return _monitor_instance
