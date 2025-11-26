import datetime
from typing import List, Optional, Dict, Callable

class StepResult:
    def __init__(self, step_name: str, action: str, success: bool, reason: Optional[str] = None, data: Optional[Dict] = None):
        self.timestamp = datetime.datetime.now().isoformat()
        self.step_name = step_name
        self.action = action
        self.success = success
        self.reason = reason
        self.data = data or {}

    def to_dict(self):
        return {
            "timestamp": self.timestamp,
            "step_name": self.step_name,
            "action": self.action,
            "success": self.success,
            "reason": self.reason,
            "data": self.data
        }

class StepLogger:
    IGNORED_ACTIONS = {
        "mouse_move", "mousemove",
        "mouse_release", "mouseup", "mousedown",
        "user_stopped_record", "monitoring_stopped",
        "window", "win_focus", "win_change"
    }

    def record_step(self, step_name: str, action: str, success: bool, reason: Optional[str] = None, data: Optional[Dict] = None):
        if action.lower() in self.IGNORED_ACTIONS:
            return
        return self.log_step(step_name, action, success, reason, data)
    def __init__(self):
        self.steps: List[StepResult] = []
        self.stopped = False
        self.fail_reason = None
        self.on_step_recorded: Optional[Callable[[StepResult], None]] = None  # callback cho FlowEditor

    def log_step(self, step_name: str, action: str, success: bool, reason: Optional[str] = None, data: Optional[Dict] = None):
        result = StepResult(step_name, action, success, reason, data)
        self.steps.append(result)
        if self.on_step_recorded:
            self.on_step_recorded(result)
        if not success:
            self.stopped = True
            self.fail_reason = reason
        return result

    def should_continue(self):
        return not self.stopped

    def get_log(self):
        return [step.to_dict() for step in self.steps]

    def clear(self):
        self.steps.clear()
        self.stopped = False
        self.fail_reason = None

    def last_step(self):
        return self.steps[-1] if self.steps else None

    def fail(self, step_name: str, action: str, reason: str, data: Optional[Dict] = None):
        return self.log_step(step_name, action, False, reason, data)

    def success(self, step_name: str, action: str, data: Optional[Dict] = None):
        return self.log_step(step_name, action, True, None, data)
