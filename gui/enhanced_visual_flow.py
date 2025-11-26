"""Enhanced visual components for live flow recording with app grouping and clear display."""
from PyQt6.QtWidgets import QGraphicsRectItem

# Dummy classes to prevent import error if not used
class ActivityIndicator(QGraphicsRectItem):
    def __init__(self):
        super().__init__(0, 0, 1, 1)
    def start_animation(self):
        pass
    def stop_animation(self):
        pass
    def update_activity(self, activity_type: str, app_name: str = ""):
        pass

class AppHeaderNode(QGraphicsRectItem):
    def __init__(self, app_name, x=0, y=0):
        super().__init__()

class EnhancedFlowNode(QGraphicsRectItem):
    def __init__(self, node_type, title, x=0, y=0, details=None):
        super().__init__()
        self.node_type = node_type
        self.title = title
        self.params = {}
        self.details = details
        self.setPos(x, y)
        self.connections = []  # Fix: support connection logic like FlowNode

    def get_output_point(self):
        """Get the output connection point in scene coordinates (same logic as FlowNode)"""
        width = getattr(self, 'width', 120)
        return self.scenePos() + self.boundingRect().center() + self.mapToScene(width/2, 0) if hasattr(self, 'mapToScene') else self.scenePos() + QPointF(width/2, 0)

    def get_input_point(self):
        """Get the input connection point in scene coordinates (same logic as FlowNode)"""
        width = getattr(self, 'width', 120)
        return self.scenePos() + self.boundingRect().center() + self.mapToScene(-width/2, 0) if hasattr(self, 'mapToScene') else self.scenePos() + QPointF(-width/2, 0)

class AppGroupManager:
    def __init__(self, scene):
        pass
    def clear(self):
        pass
    def get_next_node_position(self, app_name: str) -> tuple:
        return (100, 100)
    def get_app_header(self, app_name: str):
        return None
    def get_app_nodes(self, app_name: str) -> list:
        return []
