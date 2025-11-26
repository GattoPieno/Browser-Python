"""
Automation Module - Professional automation system for antidetect browser
"""

from .scheduler import TaskScheduler, Task, TaskStatus, TaskType
from .actions import AutomationAction, ActionType, ActionResult
from .workflows import Workflow, WorkflowEngine
from .profiles import ProfileAutomation

__all__ = [
    'TaskScheduler',
    'Task',
    'TaskStatus',
    'TaskType',
    'AutomationAction',
    'ActionType',
    'ActionResult',
    'Workflow',
    'WorkflowEngine',
    'ProfileAutomation',
]
