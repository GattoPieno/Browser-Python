def get_active_app():
    # Stub for compatibility; real implementation can be added as needed
    return {"app": "Unknown", "title": "Unknown"}


# --- Minimal stubs for player.py compatibility ---
from enum import Enum

class RecordedActionType(Enum):
    NAVIGATE = "navigate"
    CLICK = "click"
    TYPE = "type"
    SELECT = "select"
    SCROLL = "scroll"
    WAIT = "wait"
    SCREENSHOT = "screenshot"
    JAVASCRIPT = "javascript"

class RecordedAction:
    def __init__(self, action_type, selector=None, value=None, url=None, x=None, y=None, timestamp=None):
        self.action_type = action_type
        self.selector = selector
        self.value = value
        self.url = url
        self.x = x
        self.y = y
        self.timestamp = timestamp or 0

    @classmethod
    def from_dict(cls, d):
        return cls(
            action_type=RecordedActionType(d.get("action_type", "")),
            selector=d.get("selector"),
            value=d.get("value"),
            url=d.get("url"),
            x=d.get("x"),
            y=d.get("y"),
            timestamp=d.get("timestamp", 0)
        )


class AutomationRecorder:
    """
    Minimal AutomationRecorder for GUI compatibility.
    Provides start_recording, stop_recording, and actions property.
    """
    def __init__(self):
        self.actions = []
        self._recording = False
        self._driver = None

    def start_recording(self, driver=None):
        """Start recording browser actions. Driver is optional stub."""
        self._recording = True
        self._driver = driver
        self.actions = []
        print("[AutomationRecorder] Started recording (stub)")

    def stop_recording(self):
        """Stop recording and return actions."""
        self._recording = False
        print(f"[AutomationRecorder] Stopped recording. Actions: {len(self.actions)}")
        return self.actions

    def add_action(self, action):
        self.actions.append(action)
