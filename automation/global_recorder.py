"""
Global System Activity Recorder
Records ALL user actions on the computer:
- Keyboard inputs (all keys pressed)
- Mouse clicks, movements, scrolls
- Active applications
- Screenshots at intervals
- Timestamps for everything
"""
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import threading
import queue

try:
    from pynput import keyboard, mouse
    from pynput.keyboard import Key, KeyCode
    PYNPUT_AVAILABLE = True
except ImportError:
    print("❌ Missing pynput library. Install with: pip install pynput")
    keyboard = mouse = None  # type: ignore
    Key = KeyCode = type(None)  # type: ignore
    PYNPUT_AVAILABLE = False

try:
    import pygetwindow as gw  # type: ignore
except ImportError:
    print("⚠️ Missing pygetwindow. Install with: pip install pygetwindow")
    gw = None

try:
    from PIL import ImageGrab  # type: ignore
except ImportError:
    print("⚠️ Missing Pillow. Install with: pip install Pillow")
    ImageGrab = None


class GlobalSystemRecorder:
    """Records all user activities on the computer"""
    
    def __init__(self, output_dir: str = "logs/system_recordings"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.is_recording = False
        self.actions: List[Dict[str, Any]] = []
        self.action_queue = queue.Queue()
        
        # Keyboard tracking
        self.keyboard_listener = None
        self.current_text_buffer = ""
        self.last_key_time = None
        
        # Mouse tracking
        self.mouse_listener = None
        self.last_mouse_pos = (0, 0)
        self.mouse_move_threshold = 50  # Only log if moved > 50 pixels
        
        # Screenshot settings
        self.screenshot_interval = 30  # seconds
        self.screenshot_thread = None
        self.screenshot_dir = self.output_dir / "screenshots"
        self.screenshot_dir.mkdir(exist_ok=True)
        
        # Session info
        self.session_id = None
        self.start_time = None
        
    def start_recording(self) -> str:
        """Start recording all system activities"""
        if self.is_recording:
            print("⚠️ Already recording!")
            return self.session_id or ""
        
        if not PYNPUT_AVAILABLE:
            print("❌ Cannot start recording: pynput library not available")
            return ""
        
        # Generate session ID
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.start_time = datetime.now()
        self.is_recording = True
        self.actions = []
        
        print(f"🔴 Started recording session: {self.session_id}")
        
        # Start keyboard listener
        self.keyboard_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self.keyboard_listener.start()
        
        # Start mouse listener
        self.mouse_listener = mouse.Listener(
            on_move=self._on_mouse_move,
            on_click=self._on_mouse_click,
            on_scroll=self._on_mouse_scroll
        )
        self.mouse_listener.start()
        
        # Start screenshot thread
        self.screenshot_thread = threading.Thread(target=self._screenshot_loop, daemon=True)
        self.screenshot_thread.start()
        
        # Start action processor thread
        self.processor_thread = threading.Thread(target=self._process_actions, daemon=True)
        self.processor_thread.start()
        
        # Log initial state
        self._log_action({
            "type": "session_start",
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat(),
            "active_window": self._get_active_window()
        })
        
        return self.session_id
    
    def stop_recording(self) -> Dict[str, Any]:
        """Stop recording and save to file"""
        if not self.is_recording:
            print("⚠️ Not recording!")
            return {}
        
        self.is_recording = False
        
        # Stop listeners
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        if self.mouse_listener:
            self.mouse_listener.stop()
        
        # Flush text buffer
        if self.current_text_buffer:
            self._flush_text_buffer()
        
        # Log session end
        self._log_action({
            "type": "session_end",
            "session_id": self.session_id,
            "end_time": datetime.now().isoformat(),
            "total_actions": len(self.actions)
        })
        
        # Wait for queue to empty
        self.action_queue.join()
        
        # Save to file
        result = self._save_recording()
        
        print(f"⏹️ Stopped recording session: {self.session_id}")
        print(f"📊 Total actions recorded: {len(self.actions)}")
        
        return result
    
    def _on_key_press(self, key):
        """Handle key press event"""
        if not self.is_recording:
            return
        
        try:
            # Get key character
            if hasattr(key, 'char') and key.char is not None:
                char = key.char
                self.current_text_buffer += char
                self.last_key_time = time.time()
            else:
                # Special keys (Enter, Space, etc.)
                # Flush current buffer if exists
                if self.current_text_buffer:
                    self._flush_text_buffer()
                
                key_name = self._get_key_name(key)
                self.action_queue.put({
                    "type": "key_press",
                    "key": key_name,
                    "timestamp": datetime.now().isoformat(),
                    "active_window": self._get_active_window()
                })
        except Exception as e:
            print(f"❌ Error in key_press: {e}")
    
    def _on_key_release(self, key):
        """Handle key release event"""
        if not self.is_recording:
            return
        
        # Check if we should flush text buffer (after 2 seconds of no typing)
        if self.current_text_buffer and self.last_key_time:
            if time.time() - self.last_key_time > 2:
                self._flush_text_buffer()
    
    def _flush_text_buffer(self):
        """Flush accumulated text to actions"""
        if not self.current_text_buffer:
            return
        
        self.action_queue.put({
            "type": "text_input",
            "text": self.current_text_buffer,
            "length": len(self.current_text_buffer),
            "timestamp": datetime.now().isoformat(),
            "active_window": self._get_active_window()
        })
        
        self.current_text_buffer = ""
        self.last_key_time = None
    
    def _on_mouse_move(self, x, y):
        """Handle mouse move event"""
        if not self.is_recording:
            return
        
        # Only log significant movements (reduce noise)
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
        """Handle mouse click event"""
        if not self.is_recording:
            return
        
        if pressed:  # Only log press, not release
            self.action_queue.put({
                "type": "mouse_click",
                "x": x,
                "y": y,
                "button": str(button).replace("Button.", ""),
                "timestamp": datetime.now().isoformat(),
                "active_window": self._get_active_window()
            })
    
    def _on_mouse_scroll(self, x, y, dx, dy):
        """Handle mouse scroll event"""
        if not self.is_recording:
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
        """Take screenshots at regular intervals"""
        while self.is_recording:
            try:
                if ImageGrab:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                    screenshot_path = self.screenshot_dir / f"screen_{timestamp}.png"
                    
                    screenshot = ImageGrab.grab()
                    screenshot.save(screenshot_path)
                    
                    self.action_queue.put({
                        "type": "screenshot",
                        "path": str(screenshot_path),
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    print(f"📸 Screenshot saved: {screenshot_path.name}")
            except Exception as e:
                print(f"❌ Screenshot error: {e}")
            
            time.sleep(self.screenshot_interval)
    
    def _process_actions(self):
        """Process actions from queue and add to list"""
        while self.is_recording or not self.action_queue.empty():
            try:
                action = self.action_queue.get(timeout=1)
                self._log_action(action)
                self.action_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ Error processing action: {e}")
    
    def _log_action(self, action: Dict[str, Any]):
        """Add action to history"""
        self.actions.append(action)
        
        # Print to console (optional, can be disabled for performance)
        action_type = action.get("type", "unknown")
        if action_type == "text_input":
            print(f"⌨️ Text: {action.get('text', '')[:50]}...")
        elif action_type == "key_press":
            print(f"⌨️ Key: {action.get('key')}")
        elif action_type == "mouse_click":
            print(f"🖱️ Click: ({action.get('x')}, {action.get('y')}) - {action.get('button')}")
        elif action_type == "mouse_scroll":
            print(f"🖱️ Scroll: {action.get('direction')}")
    
    def _get_active_window(self) -> Dict[str, str]:
        """Get currently active window information using pygetwindow + psutil + win32process"""
        try:
            import pygetwindow as gw
            import psutil
            import win32process
            win = gw.getActiveWindow()
            if not win:
                return {"app": "Unknown", "window_title": "Unknown"}
            hwnd = win._hWnd
            # Get PID from HWND
            pid = None
            try:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
            except Exception:
                pid = None
            if not pid:
                return {"app": "Unknown", "window_title": win.title}
            proc = psutil.Process(pid)
            return {
                "app": proc.name(),            # chrome.exe, explorer.exe, etc
                "window_title": win.title      # tab title hoặc app title
            }
        except Exception:
            return {"app": "Unknown", "window_title": "Unknown"}
    
    def _get_key_name(self, key) -> str:
        """Get readable key name"""
        try:
            if isinstance(key, KeyCode):
                return key.char if key.char else str(key)
            elif isinstance(key, Key):
                return key.name
            else:
                return str(key)
        except:
            return "unknown"
    
    def _save_recording(self) -> Dict[str, Any]:
        """Save recording to JSON file"""
        if not self.session_id:
            return {}
        
        output_file = self.output_dir / f"recording_{self.session_id}.json"
        
        recording_data = {
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat() if self.start_time else "",
            "end_time": datetime.now().isoformat(),
            "duration_seconds": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0,
            "total_actions": len(self.actions),
            "actions": self.actions,
            "statistics": self._get_statistics()
        }
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(recording_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Recording saved: {output_file}")
        
        return {
            "file": str(output_file),
            "session_id": self.session_id,
            "total_actions": len(self.actions)
        }
    
    def _get_statistics(self) -> Dict[str, Any]:
        """Calculate statistics from recorded actions"""
        stats = {
            "total_actions": len(self.actions),
            "by_type": {}
        }
        
        for action in self.actions:
            action_type = action.get("type", "unknown")
            stats["by_type"][action_type] = stats["by_type"].get(action_type, 0) + 1
        
        return stats
    
    def get_status(self) -> Dict[str, Any]:
        """Get current recording status"""
        return {
            "is_recording": self.is_recording,
            "session_id": self.session_id,
            "total_actions": len(self.actions),
            "duration": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        }


# Singleton instance
_recorder_instance = None


def get_recorder() -> GlobalSystemRecorder:
    """Get or create global recorder instance"""
    global _recorder_instance
    if _recorder_instance is None:
        _recorder_instance = GlobalSystemRecorder()
    return _recorder_instance


if __name__ == "__main__":
    print("🎬 Global System Activity Recorder")
    print("=" * 50)
    print("This will record ALL your computer activities:")
    print("⌨️ Keyboard inputs")
    print("🖱️ Mouse clicks, movements, scrolls")
    print("📸 Screenshots every 30 seconds")
    print("📱 Active applications")
    print("=" * 50)
    print("\nPress Ctrl+C to stop recording\n")
    
    recorder = GlobalSystemRecorder()
    
    try:
        session_id = recorder.start_recording()
        print(f"✅ Recording started! Session: {session_id}\n")
        
        # Keep running until interrupted
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️ Stopping recording...")
        result = recorder.stop_recording()
        print(f"\n✅ Recording saved!")
        print(f"📁 File: {result.get('file')}")
        print(f"📊 Total actions: {result.get('total_actions')}")
