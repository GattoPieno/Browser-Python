import threading
import time
import datetime
from collections import deque
from typing import Dict, Any
try:
    from pynput import keyboard, mouse
except ImportError:
    keyboard = None
    mouse = None
try:
    import win32gui
except ImportError:
    win32gui = None
try:
    import pygetwindow as gw
except ImportError:
    gw = None

class LiveComputerMonitor:
    def __init__(self, on_activity_callback=None):
        self.on_activity = on_activity_callback
        # Activity buffer
        self.activity_buffer = deque(maxlen=1000)
        # Statistics
        self.stats = {
            'keyboard_events': 0,
            'mouse_events': 0,
            'window_changes': 0,
            'total_activities': 0
        }
        self.is_monitoring = False
        self.keyboard_listener = None
        self.mouse_listener = None
        self.window_monitor_thread = None
        self.process_monitor_thread = None
        self.idle_monitor_thread = None
        self._idle_lock = threading.Lock()
        self._idle_active = False
        self._last_activity_time = time.time()
        self.last_activity_time = None
        self.last_action_time = None
        self.idle_threshold = 60  # seconds
        self.current_app = ''
        self.current_window = ''
        self.current_process = ''
        self._input_buffer = []
        self._input_start_time = None
        self._input_last_time = None
        self._input_window = None
        self._input_app = None
        self._input_timer = None
        self._mouse_press_times = {}
        self._input_group_timeout = 1.0  # seconds for grouping input

    def _build_event(self, event_type, app_info, dom_info, pos, text, keys, wait_before_ms, duration_ms, extra):
        # Placeholder for event building logic
        event = {
            'event_type': event_type,
            'app_info': app_info,
            'dom_info': dom_info,
            'pos': pos,
            'text': text,
            'keys': keys,
            'wait_before_ms': wait_before_ms,
            'duration_ms': duration_ms,
            'extra': extra
        }
        return event

    def start(self):
        """Start monitoring all computer activities"""
        if self.is_monitoring:
            print("⚠️ Already monitoring!")
            return
        self.is_monitoring = True
        print("🎬 Starting live computer monitoring...")
        print(f"📋 Callback set: {self.on_activity is not None}")
        
        # Start keyboard listener
        self.keyboard_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self.keyboard_listener.start()
        print("✅ Keyboard listener started")
        
        # Start mouse listener
        self.mouse_listener = mouse.Listener(
            on_move=self._on_mouse_move,
            on_click=self._on_mouse_click,
            on_scroll=self._on_mouse_scroll
        )
        self.mouse_listener.start()
        print("✅ Mouse listener started")
        
        # Start window monitor
        self.window_monitor_thread = threading.Thread(
            target=self._monitor_active_window,
            daemon=True
        )
        self.window_monitor_thread.start()
        print("✅ Window monitor started")

        # Start process monitor for app launches
        self.process_monitor_thread = threading.Thread(
            target=self._monitor_processes,
            daemon=True
        )
        self.process_monitor_thread.start()
        print("✅ Process monitor started")
    def _monitor_processes(self):
        """Monitor running processes and emit 'open_app' when a new app with a window is launched."""
        import psutil
        known_pids = set(p.pid for p in psutil.process_iter(['pid']))
        while self.is_monitoring:
            try:
                current_pids = set()
                for proc in psutil.process_iter(['pid', 'name', 'exe', 'username']):
                    current_pids.add(proc.pid)
                    if proc.pid not in known_pids:
                        # New process detected
                        try:
                            # Only emit if process has a window (visible app)
                            # Use pygetwindow to find window for this process
                            import pygetwindow as gw
                            windows = gw.getAllWindows()
                            win = next((w for w in windows if hasattr(w, 'process') and callable(w.process) and w.process() == proc.pid), None)
                            if win and win.title:
                                self._emit_activity('open_app', {
                                    'app_name': proc.name(),
                                    'app_path': proc.info.get('exe', ''),
                                    'window': win.title,
                                    'user': proc.info.get('username', ''),
                                    'pid': proc.pid
                                })
                        except Exception:
                            pass
                known_pids = current_pids
            except Exception:
                pass
            time.sleep(1)
        # Start idle monitor
        self.idle_monitor_thread = threading.Thread(
            target=self._monitor_idle,
            daemon=True
        )
        self.idle_monitor_thread.start()
        print("✅ Idle monitor started")
        
        # Send start event
        self._emit_activity('monitoring_started', {
            'timestamp': datetime.datetime.now().isoformat(),
            'message': 'Live monitoring started'
        })
        
        print("✅ Live monitoring active!")
        print(f"📊 Press some keys to test...")
        
    def stop(self):
        """Stop monitoring"""
        if not self.is_monitoring:
            return
            
        print("🛑 Stopping live monitoring...")
        self.is_monitoring = False
        
        # Stop listeners
        if self.keyboard_listener:
            self.keyboard_listener.stop()
            self.keyboard_listener = None
            
        if self.mouse_listener:
            self.mouse_listener.stop()
            self.mouse_listener = None
            
        # Send stop event
        self._emit_activity('monitoring_stopped', {
            'timestamp': datetime.datetime.now().isoformat(),
            'statistics': self.stats.copy()
        })
        print(f"✅ Monitoring stopped. Stats: {self.stats}")

    def _monitor_idle(self):
        """Background thread to detect idle/waiting periods and emit 'idle' events."""
        while self.is_monitoring:
            time.sleep(0.5)
            with self._idle_lock:
                now = time.time()
                idle_time = now - self._last_activity_time
                if idle_time >= self.idle_threshold and not self._idle_active:
                    # Emit idle event
                    self._idle_active = True
                    self._emit_activity('idle', {
                        'duration': idle_time,
                        'window': self.current_window,
                        'app': self.current_app,
                        'press_time': datetime.datetime.now().isoformat()
                    })
                elif idle_time < self.idle_threshold and self._idle_active:
                    # Activity resumed
                    self._idle_active = False
        
    def _emit_activity(self, activity_type: str, data: Dict[str, Any]):
        """Emit activity to callback using strict event schema."""
        now = datetime.datetime.now()
        print(f"🔔 Activity detected: {activity_type}")
        delay = None
        if self.last_action_time:
            delay = (now - self.last_action_time).total_seconds()

        # Build app info
        app_info = {
            'exe': getattr(self, 'current_app', ''),
            'title': getattr(self, 'current_window', ''),
            'pid': getattr(self, 'current_process', '')
        }
        # Build dom info (browser integration will update this)
        dom_info = {'url': data.get('url', ''), 'xpath': data.get('xpath', ''), 'css': data.get('css', '')}
        # Build pos info
        pos = {'x': data.get('x'), 'y': data.get('y')}
        # Build keys
        keys = [data.get('key')] if 'key' in data else []
        # Build event
        event = self._build_event(
            event_type=activity_type,
            app_info=app_info,
            dom_info=dom_info,
            pos=pos,
            text=data.get('input', data.get('text', '')),
            keys=keys,
            wait_before_ms=int(delay * 1000) if delay else 0,
            duration_ms=int(data.get('duration', 0) * 1000) if 'duration' in data else 0,
            extra=data
        )
        # Add to buffer
        self.activity_buffer.append(event)
        if self.on_activity:
            try:
                print(f"📞 Calling callback for {activity_type}")
                self.on_activity(activity_type, event)
                print(f"✅ Callback completed for {activity_type}")
            except Exception as e:
                print(f"❌ Error in activity callback: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"⚠️ No callback set for {activity_type}")
        self.last_activity_time = time.time()

        # Reset idle timer on any activity except 'idle'
        if activity_type != 'idle':
            with self._idle_lock:
                self._last_activity_time = time.time()
        
    # ========== KEYBOARD MONITORING ==========
    
    def _on_key_press(self, key):
        """Handle key press and record press time"""
        # Get key name
        try:
            key_name = key.char
            key_display = key.char
        except AttributeError:
            key_name = str(key)
            key_display = key_name.replace('Key.', '')

        print(f"⌨️ Key pressed: {key_display}")

        self.stats['keyboard_events'] += 1

        # Record press time
        if not hasattr(self, '_key_press_times'):
            self._key_press_times = {}
        self._key_press_times[key_name] = time.time()

        # --- Grouping logic ---
        now = time.time()
        if self._input_start_time is None:
            self._input_window = self.current_window
            self._input_app = self.current_app
        self._input_last_time = now

        # Add to buffer if printable
        if len(key_display) == 1 and key_display.isprintable():
            self._input_buffer.append(key_display)
        elif key_name in ('Key.space', ' '):
            self._input_buffer.append(' ')
        # If Enter, Tab, or Esc, treat as end of input
        if key_name in ('Key.enter', 'Key.tab', 'Key.esc'):
            self._emit_grouped_input(final_key=key_name)
        else:
            # Start/reset timer for grouping
            self._reset_input_timer()

        # Also emit individual key_press for legacy/compat
            self._emit_activity('key_press', {
                'key': key_name,
                'key_display': key_display,
                'window': self.current_window,
                'press_time': datetime.datetime.now().isoformat()
            })
    def _reset_input_timer(self):
        if self._input_timer is not None:
            self._input_timer.cancel()
        import threading
        self._input_timer = threading.Timer(self._input_group_timeout, self._emit_grouped_input)
        self._input_timer.daemon = True
        self._input_timer.start()

    def _emit_grouped_input(self, final_key=None):
        try:
            if self._input_timer is not None:
                self._input_timer.cancel()
                self._input_timer = None
                # no-op
                self._input_start_time = None
                self._input_last_time = None
                self._input_window = None
                self._input_app = None
                return
            input_str = ''.join(self._input_buffer)
            start_time = self._input_start_time or time.time()
            end_time = self._input_last_time or time.time()
            duration = end_time - start_time
            event_type = 'search' if final_key == 'Key.enter' else 'input'
            self._emit_activity(event_type, {
                'input': input_str,
                'duration': duration,
                'window': self._input_window,
                'app': self._input_app,
                'end_key': final_key,
                'start_time': datetime.datetime.fromtimestamp(start_time).isoformat(),
                'end_time': datetime.datetime.fromtimestamp(end_time).isoformat()
            })
            self._input_buffer = []
            self._input_start_time = None
            self._input_last_time = None
            self._input_window = None
            self._input_app = None
        except Exception as e:
            print(f"❌ Error in grouped input emit: {e}")
            import traceback
            traceback.print_exc()
            
    def _on_key_release(self, key):
        """Handle key release and emit duration"""
        try:
            try:
                key_name = key.char
            except AttributeError:
                key_name = str(key)
            if hasattr(self, '_key_press_times') and key_name in self._key_press_times:
                press_time = self._key_press_times.pop(key_name)
                duration = time.time() - press_time
                self._emit_activity('key_release', {
                    'key': key_name,
                    'window': self.current_window,
                    'release_time': datetime.datetime.now().isoformat(),
                    'duration': duration
                })
        except Exception as e:
            print(f"❌ Error in key release: {e}")
            import traceback
            traceback.print_exc()
        
    # ========== MOUSE MONITORING ==========
    
    def _on_mouse_move(self, x, y):
        """Handle mouse move (throttled to avoid spam)"""
        # Only emit every 500ms to avoid flooding
        if self.last_activity_time and time.time() - self.last_activity_time < 0.5:
            return
            
        self.stats['mouse_events'] += 1
        
        self._emit_activity('mouse_move', {
            'x': x,
            'y': y,
            'window': self.current_window
        })

        # Reset idle timer
        with self._idle_lock:
            self._last_activity_time = time.time()
        
    def _on_mouse_click(self, x, y, button, pressed):
        """Handle mouse click and record duration"""
        button_name = str(button).replace('Button.', '')
        if pressed:
            self.stats['mouse_events'] += 1
            # Record press time
            if not hasattr(self, '_mouse_press_times'):
                self._mouse_press_times = {}
            self._mouse_press_times[button_name] = time.time()
            self._emit_activity('mouse_click', {
                'x': x,
                'y': y,
                'button': button_name,
                'window': self.current_window,
                'press_time': datetime.datetime.now().isoformat()
            })
        else:
            # On release, emit duration
            if hasattr(self, '_mouse_press_times') and button_name in self._mouse_press_times:
                press_time = self._mouse_press_times.pop(button_name)
                duration = time.time() - press_time
                self._emit_activity('mouse_release', {
                    'x': x,
                    'y': y,
                    'button': button_name,
                    'window': self.current_window,
                    'release_time': datetime.datetime.now().isoformat(),
                    'duration': duration
                })
        # Reset idle timer
        with self._idle_lock:
            self._last_activity_time = time.time()
        
    def _on_mouse_scroll(self, x, y, dx, dy):
        """Handle mouse scroll"""
        self.stats['mouse_events'] += 1
        
        direction = 'up' if dy > 0 else 'down'
        
        self._emit_activity('mouse_scroll', {
            'x': x,
            'y': y,
            'direction': direction,
            'amount': abs(dy),
            'window': self.current_window
        })

        # Reset idle timer
        with self._idle_lock:
            self._last_activity_time = time.time()
        
    # ========== WINDOW MONITORING ==========
    
    def _monitor_active_window(self):
        """Monitor active window changes"""
        last_browser_url = None
        last_browser_hwnd = None
        browser_classes = [
            'Chrome_WidgetWin_1',  # Chrome, Edge
            'MozillaWindowClass',  # Firefox
        ]
        while self.is_monitoring:
            try:
                active = gw.getActiveWindow()
                if active:
                    window_title = active.title
                    app_name = getattr(active, 'process', None)
                    if callable(app_name):
                        app_name = app_name()
                    # Check if window changed
                    if window_title != self.current_window:
                        old_window = self.current_window
                        self.current_window = window_title
                        self.stats['window_changes'] += 1
                        self._emit_activity('window_change', {
                            'from': old_window,
                            'to': window_title,
                            'app': app_name
                        })

                    # Detect browser URL changes
                    hwnd = active._hWnd if hasattr(active, '_hWnd') else None
                    class_name = win32gui.GetClassName(hwnd) if hwnd else ''
                    if class_name in browser_classes:
                        # Try to extract URL from window title
                        url = None
                        if ' - Google Chrome' in window_title:
                            # Chrome/Edge: tab title - Google Chrome
                            # Try to parse URL from title if present
                            if window_title.startswith('http'):
                                url = window_title.split(' - ')[0]
                        elif ' - YouTube' in window_title and ' - Google Chrome' in window_title:
                            url = 'https://www.youtube.com/'
                        elif ' - Microsoft Edge' in window_title:
                            if window_title.startswith('http'):
                                url = window_title.split(' - ')[0]
                        elif ' - Mozilla Firefox' in window_title:
                            if window_title.startswith('http'):
                                url = window_title.split(' - ')[0]
                        # Fallback: if looks like a URL
                        if not url and window_title.startswith('http'):
                            url = window_title.split(' - ')[0]
                        if url and (url != last_browser_url or hwnd != last_browser_hwnd):
                            self._emit_activity('open_url', {
                                'url': url,
                                'app': app_name,
                                'window': window_title,
                                'hwnd': hwnd
                            })
                            last_browser_url = url
                            last_browser_hwnd = hwnd
            except Exception:
                pass  # Ignore errors
            time.sleep(1)  # Check every second
            
    def get_stats(self):
        """Get monitoring statistics"""
        return {
            **self.stats,
            'is_monitoring': self.is_monitoring,
            'buffer_size': len(self.activity_buffer)
        }
        
    def clear_stats(self):
        """Clear statistics"""
        self.stats = {
            'keyboard_events': 0,
            'mouse_events': 0,
            'window_changes': 0,
            'total_activities': 0
        }
        self.activity_buffer.clear()