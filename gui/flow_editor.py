
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QGraphicsView, QGraphicsScene,
    QGraphicsItem, QGraphicsRectItem, QGraphicsTextItem, QGraphicsLineItem,
    QLabel, QSplitter, QDialog,
    QFormLayout, QLineEdit, QComboBox, QSpinBox, QTextEdit, QDialogButtonBox,
    QScrollArea, QMenu, QStyleOptionGraphicsItem,
    QGraphicsPolygonItem
)
from PyQt6.QtCore import Qt, QPointF, pyqtSignal, QMimeData
from PyQt6.QtGui import (
    QPen, QBrush, QColor, QPainter, QFont, QDrag, QPainterPath,
    QLinearGradient, QAction
)
from typing import List, Dict, Any, Optional
import json
from datetime import datetime
from utils.step_logger import StepLogger


class FlowNodeType:
    """Node types for flow editor"""
    START = "start"
    END = "end"
    ACTION = "action"
    CONDITION = "condition"
    LOOP = "loop"
    DELAY = "delay"
    BROWSER = "browser"
    NAVIGATION = "navigation"
    CLICK = "click"
    INPUT = "input"
    SCREENSHOT = "screenshot"
    SCRIPT = "script"
    HTTP_REQUEST = "http_request"
    DATABASE = "database"
    FILE_OPERATION = "file_operation"


class FlowConnection:
    """Connection between nodes"""
    def __init__(self, from_node: 'FlowNode', to_node: 'FlowNode', 
                 condition: Optional[str] = None):
        self.from_node = from_node
        self.to_node = to_node
        self.condition = condition  # For conditional branches
        self.line_item: Optional[QGraphicsLineItem] = None


class FlowNode(QGraphicsRectItem):
    """Visual node in flow editor"""
    
    NODE_WIDTH = 200
    NODE_HEIGHT = 80
    
    # Node colors by type
    NODE_COLORS = {
        FlowNodeType.START: "#4CAF50",
        FlowNodeType.END: "#F44336",
        FlowNodeType.ACTION: "#2196F3",
        FlowNodeType.CONDITION: "#FF9800",
        FlowNodeType.LOOP: "#9C27B0",
        FlowNodeType.DELAY: "#795548",
        FlowNodeType.BROWSER: "#00BCD4",
        FlowNodeType.NAVIGATION: "#3F51B5",
        FlowNodeType.CLICK: "#E91E63",
        FlowNodeType.INPUT: "#673AB7",
        FlowNodeType.SCREENSHOT: "#009688",
        FlowNodeType.SCRIPT: "#FF5722",
        FlowNodeType.HTTP_REQUEST: "#8BC34A",
        FlowNodeType.DATABASE: "#FFC107",
        FlowNodeType.FILE_OPERATION: "#607D8B"
    }
    
    # Node icons (using Unicode characters)
    NODE_ICONS = {
        FlowNodeType.START: "▶",
        FlowNodeType.END: "■",
        FlowNodeType.ACTION: "⚡",
        FlowNodeType.CONDITION: "◆",
        FlowNodeType.LOOP: "↻",
        FlowNodeType.DELAY: "⏱",
        FlowNodeType.BROWSER: "🌐",
        FlowNodeType.NAVIGATION: "➜",
        FlowNodeType.CLICK: "👆",
        FlowNodeType.INPUT: "⌨",
        FlowNodeType.SCREENSHOT: "📷",
        FlowNodeType.SCRIPT: "📝",
        FlowNodeType.HTTP_REQUEST: "🌍",
        FlowNodeType.DATABASE: "🗄",
        FlowNodeType.FILE_OPERATION: "📁"
    }
    
    def __init__(self, node_type: str, title: str, x: float = 0, y: float = 0, app_name: str = '', app_path: str = '', config: Optional[Dict[str, Any]] = None):
        super().__init__(0, 0, self.NODE_WIDTH, self.NODE_HEIGHT)
        
        self.node_type = node_type
        self.title = title
        self.node_id = f"{node_type}_{id(self)}"
        self.config: Dict[str, Any] = config if config else {}
        self.app_name = app_name
        self.app_path = app_path
        
        # Visual settings
        self.setPos(x, y)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        
        # Setup appearance
        color = QColor(self.NODE_COLORS.get(node_type, "#757575"))
        
        # Create gradient
        gradient = QLinearGradient(0, 0, 0, self.NODE_HEIGHT)
        gradient.setColorAt(0, color.lighter(120))
        gradient.setColorAt(1, color)
        
        self.setBrush(QBrush(gradient))
        self.setPen(QPen(color.darker(130), 2))
        
        # Rounded corners
        self.setFlags(self.flags() | QGraphicsItem.GraphicsItemFlag.ItemClipsToShape)
        
        # Add icon and title text
        self.icon_text = QGraphicsTextItem(self)
        icon = self.NODE_ICONS.get(node_type, "●")
        self.icon_text.setPlainText(icon)
        self.icon_text.setDefaultTextColor(QColor("white"))
        font = QFont("Segoe UI Emoji", 20)
        self.icon_text.setFont(font)
        self.icon_text.setPos(10, 10)
        
        self.title_text = QGraphicsTextItem(self)
        self.title_text.setPlainText(title)
        self.title_text.setDefaultTextColor(QColor("white"))
        title_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        self.title_text.setFont(title_font)
        self.title_text.setPos(50, 10)
        self.title_text.setTextWidth(140)
        
        # Add subtitle for config info
        self.subtitle_text = QGraphicsTextItem(self)
        self.subtitle_text.setDefaultTextColor(QColor(255, 255, 255, 180))
        subtitle_font = QFont("Segoe UI", 8)
        self.subtitle_text.setFont(subtitle_font)
        self.subtitle_text.setPos(50, 40)
        self.subtitle_text.setTextWidth(140)
        
        # App info label
        self.app_info_text = QGraphicsTextItem(self)
        self.app_info_text.setDefaultTextColor(QColor(200, 255, 255, 200))
        app_font = QFont("Segoe UI", 8, QFont.Weight.Normal)
        self.app_info_text.setFont(app_font)
        self.app_info_text.setPos(50, 60)
        self.app_info_text.setTextWidth(140)
        self.update_app_info()
        
        # Connection points
        self.connections_from: List[FlowConnection] = []
        self.connections_to: List[FlowConnection] = []
    
    def set_config(self, config: Dict[str, Any]):
        """Set node configuration"""
        self.config = config
        # Optionally update app/path if present in config
        if 'app_name' in config:
            self.app_name = config['app_name']
        if 'app_path' in config:
            self.app_path = config['app_path']
        self.update_subtitle()
        self.update_app_info()
    
    def update_subtitle(self):
        """Update subtitle based on config"""
        if not self.config:
            self.subtitle_text.setPlainText("")
            return
        
        # Show key config info
        info_parts: List[str] = []
        if self.node_type == FlowNodeType.DELAY:
            info_parts.append(f"{self.config.get('seconds', 0)}s")
        elif self.node_type == FlowNodeType.NAVIGATION:
            url = str(self.config.get('url', ''))
            info_parts.append(url[:20] + "..." if len(url) > 20 else url)
        elif self.node_type == FlowNodeType.CLICK:
            info_parts.append(str(self.config.get('selector', '')))
        elif self.node_type == FlowNodeType.INPUT:
            text_val = str(self.config.get('text', ''))
            info_parts.append(f"→ {text_val[:15]}")
        
        # Add app/path info if available
        if getattr(self, 'app_name', '') or getattr(self, 'app_path', ''):
            info_parts.append(f"[{self.app_name} | {self.app_path}]")
        
        self.subtitle_text.setPlainText("\n".join(info_parts))
    
    def update_app_info(self):
        """Update app info display"""
        if self.app_name or self.app_path:
            self.app_info_text.setPlainText(f"App: {self.app_name}\nPath: {self.app_path}")
        else:
            self.app_info_text.setPlainText("")
    
    def shape(self) -> QPainterPath:
        """Custom shape with rounded corners"""
        path = QPainterPath()
        path.addRoundedRect(self.rect(), 10, 10)
        return path
    
    def paint(self, painter: Optional[QPainter], option: Optional[QStyleOptionGraphicsItem], widget: Optional[QWidget] = None) -> None:  # type: ignore
        """Custom paint with rounded corners"""
        if painter is None:
            return
        
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw shadow
        if self.isSelected():
            shadow_rect = self.rect().adjusted(-3, -3, 3, 3)
            painter.setBrush(QBrush(QColor(0, 0, 0, 50)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(shadow_rect, 12, 12)
        
        # Draw node
        painter.setBrush(self.brush())
        painter.setPen(self.pen())
        painter.drawRoundedRect(self.rect(), 10, 10)
        
        # Draw selection border
        if self.isSelected():
            painter.setPen(QPen(QColor("#FFD700"), 3, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(self.rect(), 10, 10)
    
    def itemChange(self, change: QGraphicsItem.GraphicsItemChange, value: Any) -> Any:  # type: ignore
        """Handle item changes (for updating connections)"""
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            # Update connection lines
            for conn in self.connections_from:
                if conn.line_item and hasattr(conn.line_item, 'update_line'):
                    conn.line_item.update_line()  # type: ignore
            for conn in self.connections_to:
                if conn.line_item and hasattr(conn.line_item, 'update_line'):
                    conn.line_item.update_line()  # type: ignore
        
        return super().itemChange(change, value)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize node to dictionary"""
        return {
            'id': self.node_id,
            'type': self.node_type,
            'title': self.title,
            'x': self.pos().x(),
            'y': self.pos().y(),
            'app_name': getattr(self, 'app_name', ''),
            'app_path': getattr(self, 'app_path', ''),
            'config': self.config
        }
    
    def get_center_point(self) -> QPointF:
        """Get center point for connections"""
        return self.pos() + QPointF(self.NODE_WIDTH / 2, self.NODE_HEIGHT / 2)


class ConnectionLine(QGraphicsLineItem):
    """Visual connection line between nodes"""
    
    def __init__(self, connection: FlowConnection):
        super().__init__()
        self.connection = connection
        
        # Style
        pen = QPen(QColor("#757575"), 2)
        pen.setStyle(Qt.PenStyle.SolidLine)
        self.setPen(pen)
        
        # Arrow head
        self.arrow_size = 10
        self.arrow_head = QGraphicsPolygonItem(self)
        self.arrow_head.setBrush(QBrush(QColor("#757575")))
        self.arrow_head.setPen(QPen(Qt.PenStyle.NoPen))
        
        # Condition label
        if connection.condition:
            self.label = QGraphicsTextItem(connection.condition, self)
            self.label.setDefaultTextColor(QColor("#FF9800"))
            font = QFont("Segoe UI", 8, QFont.Weight.Bold)
            self.label.setFont(font)
        
        self.update_line()
    
    def update_line(self):
        """Update line position based on nodes"""
        from_point = self.connection.from_node.get_center_point()
        to_point = self.connection.to_node.get_center_point()
        
        self.setLine(from_point.x(), from_point.y(), to_point.x(), to_point.y())
        
        # Update arrow head
        line = self.line()
        angle = line.angle()
        
        from PyQt6.QtGui import QPolygonF, QTransform
        arrow = QPolygonF([
            QPointF(0, 0),
            QPointF(-self.arrow_size, self.arrow_size / 2),
            QPointF(-self.arrow_size, -self.arrow_size / 2)
        ])
        
        transform = QTransform()
        transform.translate(to_point.x(), to_point.y())
        transform.rotate(-angle)
        
        self.arrow_head.setPolygon(transform.map(arrow))
        
        # Update label position
        if hasattr(self, 'label'):
            mid_point = (from_point + to_point) / 2
            self.label.setPos(mid_point.x(), mid_point.y() - 20)


class NodeConfigDialog(QDialog):
    """Dialog for configuring node properties"""
    
    def __init__(self, node: FlowNode, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.node = node
        self.setWindowTitle(f"Configure {node.title}")
        self.setModal(True)
        self.resize(500, 400)
        
        layout = QVBoxLayout()
        
        # Form layout for configuration
        form_layout = QFormLayout()
        self.config_widgets: Dict[str, QWidget] = {}
        
        # Add configuration fields based on node type
        self._create_config_fields(form_layout)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)  # type: ignore
        button_box.rejected.connect(self.reject)  # type: ignore
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        
        # Load existing config
        self._load_config()
    
    def _create_config_fields(self, form_layout: QFormLayout):
        """Create configuration fields based on node type"""
        node_type = self.node.node_type
        
        if node_type == FlowNodeType.DELAY:
            seconds = QSpinBox()
            seconds.setRange(1, 3600)
            seconds.setValue(5)
            seconds.setSuffix(" seconds")
            self.config_widgets['seconds'] = seconds
            form_layout.addRow("Delay Duration:", seconds)
        
        elif node_type == FlowNodeType.NAVIGATION:
            url = QLineEdit()
            url.setPlaceholderText("https://example.com")
            self.config_widgets['url'] = url
            form_layout.addRow("URL:", url)
            
            wait_for_load = QComboBox()
            wait_for_load.addItems(["Yes", "No"])  # type: ignore
            self.config_widgets['wait_for_load'] = wait_for_load
            form_layout.addRow("Wait for Page Load:", wait_for_load)
        
        elif node_type == FlowNodeType.CLICK:
            selector = QLineEdit()
            selector.setPlaceholderText("#button-id or .button-class")
            self.config_widgets['selector'] = selector
            form_layout.addRow("CSS Selector:", selector)
            
            wait_before = QSpinBox()
            wait_before.setRange(0, 60)
            wait_before.setSuffix(" seconds")
            self.config_widgets['wait_before'] = wait_before
            form_layout.addRow("Wait Before Click:", wait_before)
        
        elif node_type == FlowNodeType.INPUT:
            selector = QLineEdit()
            selector.setPlaceholderText("#input-id")
            self.config_widgets['selector'] = selector
            form_layout.addRow("Input Selector:", selector)
            
            text = QLineEdit()
            text.setPlaceholderText("Text to type")
            self.config_widgets['text'] = text
            form_layout.addRow("Text:", text)
            
            clear_first = QComboBox()
            clear_first.addItems(["Yes", "No"])  # type: ignore
            self.config_widgets['clear_first'] = clear_first
            form_layout.addRow("Clear Field First:", clear_first)
        
        elif node_type == FlowNodeType.SCREENSHOT:
            filename = QLineEdit()
            filename.setPlaceholderText("screenshot.png")
            self.config_widgets['filename'] = filename
            form_layout.addRow("Filename:", filename)
            
            full_page = QComboBox()
            full_page.addItems(["Full Page", "Visible Area"])  # type: ignore
            self.config_widgets['full_page'] = full_page
            form_layout.addRow("Screenshot Type:", full_page)
        
        elif node_type == FlowNodeType.SCRIPT:
            script = QTextEdit()
            script.setPlaceholderText("JavaScript code...")
            script.setMinimumHeight(200)
            self.config_widgets['script'] = script
            form_layout.addRow("JavaScript Code:", script)
        
        elif node_type == FlowNodeType.CONDITION:
            condition_type = QComboBox()
            condition_type.addItems([  # type: ignore
                "Element Exists",
                "Element Visible",
                "Text Contains",
                "URL Contains",
                "Custom JavaScript"
            ])
            self.config_widgets['condition_type'] = condition_type
            form_layout.addRow("Condition Type:", condition_type)
            
            value = QLineEdit()
            value.setPlaceholderText("Condition value...")
            self.config_widgets['value'] = value
            form_layout.addRow("Value:", value)
        
        elif node_type == FlowNodeType.LOOP:
            loop_type = QComboBox()
            loop_type.addItems(["Fixed Count", "While Condition", "For Each Element"])  # type: ignore
            self.config_widgets['loop_type'] = loop_type
            form_layout.addRow("Loop Type:", loop_type)
            
            count = QSpinBox()
            count.setRange(1, 1000)
            count.setValue(10)
            self.config_widgets['count'] = count
            form_layout.addRow("Iterations:", count)
        
        elif node_type == FlowNodeType.HTTP_REQUEST:
            method = QComboBox()
            method.addItems(["GET", "POST", "PUT", "DELETE"])  # type: ignore
            self.config_widgets['method'] = method
            form_layout.addRow("Method:", method)
            
            url = QLineEdit()
            url.setPlaceholderText("https://api.example.com/endpoint")
            self.config_widgets['url'] = url
            form_layout.addRow("URL:", url)
            
            headers = QTextEdit()
            headers.setPlaceholderText('{"Content-Type": "application/json"}')
            headers.setMaximumHeight(80)
            self.config_widgets['headers'] = headers
            form_layout.addRow("Headers (JSON):", headers)
            
            body = QTextEdit()
            body.setPlaceholderText('Request body...')
            body.setMaximumHeight(80)
            self.config_widgets['body'] = body
            form_layout.addRow("Body:", body)
        
        # Add common fields
        timeout = QSpinBox()
        timeout.setRange(0, 300)
        timeout.setValue(30)
        timeout.setSuffix(" seconds")
        self.config_widgets['timeout'] = timeout
        form_layout.addRow("Timeout:", timeout)
        
        notes = QTextEdit()
        notes.setPlaceholderText("Notes about this step...")
        notes.setMaximumHeight(60)
        self.config_widgets['notes'] = notes
        form_layout.addRow("Notes:", notes)
    
    def _load_config(self):
        """Load existing configuration"""
        for key, widget in self.config_widgets.items():
            value = self.node.config.get(key)
            if value is None:
                continue
            
            if isinstance(widget, QLineEdit):
                widget.setText(str(value))
            elif isinstance(widget, QSpinBox):
                widget.setValue(int(value))
            elif isinstance(widget, QComboBox):
                index = widget.findText(str(value))
                if index >= 0:
                    widget.setCurrentIndex(index)
            elif isinstance(widget, QTextEdit):
                widget.setPlainText(str(value))
    
    def get_config(self) -> Dict[str, Any]:
        """Get configuration from widgets"""
        config: Dict[str, Any] = {}
        for key, widget in self.config_widgets.items():
            if isinstance(widget, QLineEdit):
                config[key] = widget.text()
            elif isinstance(widget, QSpinBox):
                config[key] = widget.value()
            elif isinstance(widget, QComboBox):
                config[key] = widget.currentText()
            elif isinstance(widget, QTextEdit):
                config[key] = widget.toPlainText()
        
        return config


class FlowEditorView(QGraphicsView):
    def clear_flow(self):
        """Remove all nodes and connections from the canvas."""
        scene = self.scene()
        if scene:
            for item in list(scene.items()):
                scene.removeItem(item)
        self.last_node = None
        self.group_nodes = {}
        self.node_x = 100
        self.node_y = 100
        if hasattr(self, 'step_logger') and self.step_logger:
            self.step_logger.clear()
    """Main view for flow editor"""
    
    node_double_clicked = pyqtSignal(FlowNode)
    
    def __init__(self, scene: QGraphicsScene):
        super().__init__(scene)
        
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        
        # Enable drag and drop
        self.setAcceptDrops(True)
        
        # Connection mode
        self.connecting_mode = False
        self.connection_start_node: Optional[FlowNode] = None
        self.temp_line: Optional[QGraphicsLineItem] = None
        
        # Zoom
        self.zoom_factor = 1.0
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        
        self.step_logger = StepLogger()
        self.step_logger.on_step_recorded = self.add_node_from_action
        self.last_node = None
        self.node_x = 100
        self.node_y = 100
    def add_node_from_action(self, step):
        # Only show important actions: start, open_url, click, type_text, end
        MAIN_ACTIONS = ["start", "open_url", "click", "type_text", "end"]
        action = step.action.lower().strip()
        config = step.data
        # Filter out noise and window nodes
        IGNORED = [
            "mouse_move", "mousemove", "mouse_release", "mouseup", "mousedown",
            "monitoring_stopped", "user_stopped_record", "window", "win_focus", "win_active", "win_change",
            "drag_enter", "drag_exit", "hover", "mouseover", "mouseout"
        ]
        if any(action == i or action.startswith(i) for i in IGNORED):
            return

        # Only allow main actions
        if not any(action.startswith(a) for a in MAIN_ACTIONS):
            return

        # Group consecutive clicks
        if self.last_node and action.startswith("click") and self.last_node.title.lower().startswith("click"):
            count = self.last_node.config.get("_repeat", 1)
            count += 1
            self.last_node.config["_repeat"] = count
            self.last_node.title_text.setPlainText(f"Click (x{count})")
            self.last_node.config.update(config)
            if hasattr(self.last_node, 'update_subtitle'):
                self.last_node.update_subtitle()
            return

        # Group consecutive type_text
        if self.last_node and action.startswith("type_text") and self.last_node.title.lower().startswith("type text"):
            count = self.last_node.config.get("_repeat", 1)
            count += 1
            self.last_node.config["_repeat"] = count
            self.last_node.title_text.setPlainText(f"Type Text (x{count})")
            self.last_node.config.update(config)
            if hasattr(self.last_node, 'update_subtitle'):
                self.last_node.update_subtitle()
            return

        # Layout: always in a single row, spaced horizontally
        if not hasattr(self, "main_nodes"):
            self.main_nodes = []
        x = 200 + len(self.main_nodes) * 260
        y = 200

        # Node type
        if action.startswith("start"):
            node_type = FlowNodeType.START
            title = "Start"
        elif action.startswith("open_url"):
            node_type = FlowNodeType.BROWSER
            title = "Open URL"
        elif action.startswith("click"):
            node_type = FlowNodeType.CLICK
            title = "Click"
        elif action.startswith("type_text"):
            node_type = FlowNodeType.INPUT
            title = "Type Text"
        elif action.startswith("end"):
            node_type = FlowNodeType.END
            title = "End"
        else:
            node_type = FlowNodeType.ACTION
            title = action.replace("_", " ").title()

        node = FlowNode(node_type, title, x, y, config=config)
        self.scene().addItem(node)
        self.main_nodes.append(node)

        # Connect to previous node
        if self.last_node:
            self._connect(self.last_node, node)
        self.last_node = node

        # Auto layout (single row)
        for i, n in enumerate(self.main_nodes):
            n.setPos(200 + i * 260, 200)

    def _connect(self, n1, n2, label=None):
        conn = FlowConnection(n1, n2, label)
        line = ConnectionLine(conn)
        self.scene().addItem(line)
        # Màu YES/NO
        if label == "YES":
            line.setPen(QPen(QColor("#22DD88"), 3))
        elif label == "NO":
            line.setPen(QPen(QColor("#FF6666"), 3))
        else:
            line.setPen(QPen(QColor("#66BBFF"), 2))
        n1.connections_from.append(conn)
        n2.connections_to.append(conn)

    def dragEnterEvent(self, event: Any) -> None:  # type: ignore
        """Handle drag enter"""
        if event.mimeData() and event.mimeData().hasText():
            event.acceptProposedAction()
    
    def dragMoveEvent(self, event: Any) -> None:  # type: ignore
        """Handle drag move"""
        if event.mimeData() and event.mimeData().hasText():
            event.acceptProposedAction()
    
    def dropEvent(self, event: Any) -> None:  # type: ignore
        """Handle drop to create new node and record action"""
        if event.mimeData() and event.mimeData().hasText():
            node_type = event.mimeData().text()
            pos = self.mapToScene(event.position().toPoint())  # type: ignore
            title = node_type.replace("_", " ").title()
            x_pos: float = pos.x()  # type: ignore
            y_pos: float = pos.y()  # type: ignore
            node = FlowNode(node_type, title, x_pos, y_pos)  # type: ignore
            scene = self.scene()
            if scene:
                scene.addItem(node)
                # Record action if parent is FlowEditorWindow
                parent = self.parent()
                while parent and not isinstance(parent, FlowEditorWindow):
                    parent = parent.parent()
                if parent and hasattr(parent, '_record_action'):
                    parent._record_action(f"Added node '{title}' at ({int(x_pos)}, {int(y_pos)})")
            event.acceptProposedAction()
    
    def mouseDoubleClickEvent(self, event: Any) -> None:  # type: ignore
        """Handle double click on node"""
        item = self.itemAt(event.position().toPoint())
        if isinstance(item, (FlowNode, QGraphicsTextItem)):
            # Find parent FlowNode if clicked on text
            node = item if isinstance(item, FlowNode) else item.parentItem()
            if isinstance(node, FlowNode):
                self.node_double_clicked.emit(node)
        else:
            super().mouseDoubleClickEvent(event)
    
    def wheelEvent(self, event: Any) -> None:  # type: ignore
        """Handle zoom with mouse wheel"""
        zoom_in_factor = 1.15
        zoom_out_factor = 1 / zoom_in_factor
        
        if event.angleDelta().y() > 0:
            zoom_factor = zoom_in_factor
            self.zoom_factor *= zoom_in_factor
        else:
            zoom_factor = zoom_out_factor
            self.zoom_factor *= zoom_out_factor
        
        # Limit zoom
        if 0.1 <= self.zoom_factor <= 3.0:
            self.scale(zoom_factor, zoom_factor)
        else:
            self.zoom_factor /= zoom_factor
    
    def contextMenuEvent(self, event: Any) -> None:  # type: ignore
        """Show context menu and record delete action"""
        item = self.itemAt(event.pos())
        menu = QMenu(self)
        parent = self.parent()
        while parent and not isinstance(parent, FlowEditorWindow):
            parent = parent.parent()
        if isinstance(item, FlowNode):
            configure_action = menu.addAction("⚙️ Configure")  # type: ignore
            if configure_action:
                configure_action.triggered.connect(lambda: self.node_double_clicked.emit(item))  # type: ignore
            menu.addSeparator()
            connect_action = menu.addAction("🔗 Connect To...")  # type: ignore
            if connect_action:
                connect_action.triggered.connect(lambda: self.start_connection(item))  # type: ignore
            menu.addSeparator()
            delete_action = menu.addAction("🗑️ Delete")  # type: ignore
            if delete_action:
                scene = self.scene()
                if scene:
                    def delete_and_record():
                        scene.removeItem(item)
                        if parent and hasattr(parent, '_record_action'):
                            parent._record_action(f"Deleted node '{item.title}'")
                    delete_action.triggered.connect(delete_and_record)  # type: ignore
        else:
            paste_action = menu.addAction("📋 Paste Node")  # type: ignore
            if paste_action:
                paste_action.setEnabled(False)
        menu.exec(event.globalPos())  # type: ignore
    
    def start_connection(self, node: FlowNode):
        """Start connection mode"""
        self.connecting_mode = True
        self.connection_start_node = node

    def auto_layout_force_directed(self):
        # Force-directed layout: mỗi node là một điểm, các cạnh là lực kéo
        import math
        scene = self.scene() if callable(self.scene) else self.scene
        nodes = [item for item in scene.items() if isinstance(item, FlowNode)]
        edges = []
        for node in nodes:
            for conn in getattr(node, 'connections_from', []):
                edges.append((node, conn.to_node))
        # Khởi tạo vị trí ngẫu nhiên nếu chưa có
        for i, node in enumerate(nodes):
            if node.pos().x() == 0 and node.pos().y() == 0:
                node.setPos(100 + i * 100, 100 + (i % 5) * 100)
        # Force-directed: lặp nhiều lần để tối ưu vị trí
        ITER = 50
        AREA = 2000
        k = math.sqrt(AREA / (len(nodes) + 1))
        for _ in range(ITER):
            disp = {node: [0.0, 0.0] for node in nodes}
            # Repulsive force
            for v in nodes:
                for u in nodes:
                    if u is not v:
                        dx = v.pos().x() - u.pos().x()
                        dy = v.pos().y() - u.pos().y()
                        dist = math.hypot(dx, dy) + 0.01
                        force = k * k / dist
                        disp[v][0] += dx / dist * force
                        disp[v][1] += dy / dist * force
            # Attractive force
            for v, u in edges:
                dx = v.pos().x() - u.pos().x()
                dy = v.pos().y() - u.pos().y()
                dist = math.hypot(dx, dy) + 0.01
                force = dist * dist / k
                disp[v][0] -= dx / dist * force
                disp[v][1] -= dy / dist * force
                disp[u][0] += dx / dist * force
                disp[u][1] += dy / dist * force
            # Update positions
            for node in nodes:
                x = node.pos().x() + disp[node][0] * 0.1
                y = node.pos().y() + disp[node][1] * 0.1
                # Giới hạn trong vùng
                x = min(max(x, 50), AREA)
                y = min(max(y, 50), AREA)
                node.setPos(x, y)
        # Sau khi layout, cập nhật lại các line
        for item in scene.items():
            if isinstance(item, ConnectionLine):
                item.update_line()

    def auto_layout_fruchterman_reingold(self, iterations=50, area=2000):
        # Fruchterman–Reingold Force-Directed Algorithm
        import math
        # Use self.scene() if available, else self.scene
        scene = self.scene() if callable(self.scene) else self.scene
        nodes = [item for item in scene.items() if isinstance(item, FlowNode)]
        edges = []
        for node in nodes:
            for conn in getattr(node, 'connections_from', []):
                edges.append((node, conn.to_node))
        # Khởi tạo vị trí ngẫu nhiên nếu chưa có
        for i, node in enumerate(nodes):
            if node.pos().x() == 0 and node.pos().y() == 0:
                node.setPos(100 + i * 100, 100 + (i % 5) * 100)
        # Fruchterman–Reingold parameters
        k = math.sqrt(area / (len(nodes) + 1))
        temperature = area / 10
        for _ in range(iterations):
            disp = {node: [0.0, 0.0] for node in nodes}
            # Repulsion (all pairs)
            for v in nodes:
                for u in nodes:
                    if u is not v:
                        dx = v.pos().x() - u.pos().x()
                        dy = v.pos().y() - u.pos().y()
                        dist = math.hypot(dx, dy) + 0.01
                        force = k * k / dist
                        disp[v][0] += dx / dist * force
                        disp[v][1] += dy / dist * force
            # Attraction (edges)
            for v, u in edges:
                dx = v.pos().x() - u.pos().x()
                dy = v.pos().y() - u.pos().y()
                dist = math.hypot(dx, dy) + 0.01
                force = dist * dist / k
                disp[v][0] -= dx / dist * force
                disp[v][1] -= dy / dist * force
                disp[u][0] += dx / dist * force
                disp[u][1] += dy / dist * force
            # Update positions
            for node in nodes:
                dx, dy = disp[node]
                x = node.pos().x() + max(-temperature, min(dx * 0.1, temperature))
                y = node.pos().y() + max(-temperature, min(dy * 0.1, temperature))
                # Giới hạn trong vùng
                x = min(max(x, 50), area)
                y = min(max(y, 50), area)
                node.setPos(x, y)
            # Giảm nhiệt độ mỗi vòng
            temperature *= 0.95
        # Sau khi layout, cập nhật lại các line
        for item in scene.items():
            if isinstance(item, ConnectionLine):
                item.update_line()


class FlowEditorWindow(QMainWindow):
    """Main Flow Editor Window"""
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.setWindowTitle("🎯 Flow Automation Editor")
        self.resize(1400, 800)
        
        # Create main widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        layout = QHBoxLayout(main_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel - Node palette
        palette_widget = self._create_palette()
        splitter.addWidget(palette_widget)
        
        # Center - Canvas
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(0, 0, 4000, 4000)
        self.view = FlowEditorView(self.scene)
        self.view.node_double_clicked.connect(self._configure_node)  # type: ignore
        splitter.addWidget(self.view)
        
        # Right panel - Properties (placeholder)
        properties_widget = self._create_properties_panel()
        splitter.addWidget(properties_widget)
        
        # Set splitter sizes
        splitter.setSizes([250, 900, 250])  # type: ignore
        
        layout.addWidget(splitter)
        
        # Toolbar creation removed (method does not exist)
        
        # Create menu
        self._create_menu()
        
        # Flow data
        self.nodes: List[FlowNode] = []
        self.connections: List[FlowConnection] = []

        # Action history for user actions
        from PyQt6.QtWidgets import QListWidget
        self.action_history: List[str] = []
        self.history_list = QListWidget()
        self.history_list.setMaximumWidth(350)
        self.history_list.setStyleSheet("background: #222; color: #fff; font-size: 11px; border-radius: 8px; padding: 8px;")
        self.history_list.setWindowFlags(Qt.WindowType.SubWindow)
        self.history_list.setWindowTitle("📝 Action History")
        self.history_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.history_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.history_list.setSelectionMode(self.history_list.SelectionMode.NoSelection)
        self.history_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.history_list.setMinimumHeight(200)
        self.history_list.setMaximumHeight(300)
        self.history_list.move(1050, 40)
        self.history_list.setParent(self)
        self.history_list.show()

        # Connect signals for action recording
        self.view.scene().installEventFilter(self)
        self.view.viewport().installEventFilter(self)

        # Add start node
        self._add_start_node()
    
    def _create_palette(self) -> QWidget:
        """Create node palette"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        title = QLabel("📦 Node Palette")
        title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title.setStyleSheet("padding: 10px; background: #2196F3; color: white;")
        layout.addWidget(title)
        
        # Node categories
        categories = {
            "🎬 Control Flow": [
                (FlowNodeType.START, "▶ Start"),
                (FlowNodeType.END, "■ End"),
                (FlowNodeType.CONDITION, "◆ Condition"),
                (FlowNodeType.LOOP, "↻ Loop"),
                (FlowNodeType.DELAY, "⏱ Delay"),
            ],
            "🌐 Browser Actions": [
                (FlowNodeType.BROWSER, "🌐 Open Browser"),
                (FlowNodeType.NAVIGATION, "➜ Navigate"),
                (FlowNodeType.CLICK, "👆 Click"),
                (FlowNodeType.INPUT, "⌨ Input Text"),
                (FlowNodeType.SCREENSHOT, "📷 Screenshot"),
            ],
            "⚡ Advanced": [
                (FlowNodeType.SCRIPT, "📝 Run Script"),
                (FlowNodeType.HTTP_REQUEST, "🌍 HTTP Request"),
                (FlowNodeType.DATABASE, "🗄 Database"),
                (FlowNodeType.FILE_OPERATION, "📁 File Operation"),
            ]
        }
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        
        for category_name, nodes in categories.items():
            # Category header
            header = QLabel(category_name)
            header.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            header.setStyleSheet("padding: 8px; background: #f5f5f5; margin-top: 10px;")
            scroll_layout.addWidget(header)
            
            # Node buttons
            for node_type, node_label in nodes:
                btn = QPushButton(node_label)
                btn.setMinimumHeight(40)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setStyleSheet(f"""
                    QPushButton {{
                        text-align: left;
                        padding: 8px 15px;
                        background: {FlowNode.NODE_COLORS.get(node_type, '#757575')};
                        color: white;
                        border: none;
                        border-radius: 5px;
                        font-size: 11px;
                    }}
                    QPushButton:hover {{
                        background: {QColor(FlowNode.NODE_COLORS.get(node_type, '#757575')).lighter(110).name()};
                    }}
                """)
                
                # Enable drag
                btn.setProperty('node_type', node_type)
                btn.mousePressEvent = lambda e, nt=node_type: self._start_drag(nt)  # type: ignore
                
                scroll_layout.addWidget(btn)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        # Info label
        info = QLabel("💡 Drag nodes to canvas")
        info.setStyleSheet("padding: 10px; background: #fff3cd; border-radius: 5px; margin: 10px;")
        info.setWordWrap(True)
        layout.addWidget(info)
        
        return widget
    
    def _create_properties_panel(self) -> QWidget:
        """Create properties panel"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        title = QLabel("⚙️ Properties")
        title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title.setStyleSheet("padding: 10px; background: #FF9800; color: white;")
        layout.addWidget(title)
        
        info = QLabel("Double-click a node\nto configure its properties")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setStyleSheet("padding: 20px; color: #666;")
        layout.addWidget(info)
        
        layout.addStretch()
        
        return widget
    

        toolbar.addAction(load_action)  # type: ignore
        
        toolbar.addSeparator()
        
        # Run
        run_action = QAction("▶️ Run", self)
        run_action.triggered.connect(self._run_flow)  # type: ignore
        toolbar.addAction(run_action)  # type: ignore
        
        # Stop
        stop_action = QAction("⏹️ Stop", self)
        stop_action.setEnabled(False)
        toolbar.addAction(stop_action)  # type: ignore
        
        toolbar.addSeparator()
        
        # Clear
        clear_action = QAction("🗑️ Clear All", self)
        clear_action.triggered.connect(self._clear_canvas)  # type: ignore
        toolbar.addAction(clear_action)  # type: ignore
        
        toolbar.addSeparator()
        
        # Zoom controls
        zoom_in_action = QAction("🔍+ Zoom In", self)
        zoom_in_action.triggered.connect(lambda: self.view.scale(1.2, 1.2))  # type: ignore
        toolbar.addAction(zoom_in_action)  # type: ignore
        
        zoom_out_action = QAction("🔍- Zoom Out", self)
        zoom_out_action.triggered.connect(lambda: self.view.scale(0.8, 0.8))  # type: ignore
        toolbar.addAction(zoom_out_action)  # type: ignore
        
        zoom_reset_action = QAction("🔍 Reset Zoom", self)
        zoom_reset_action.triggered.connect(self._reset_zoom)  # type: ignore
        toolbar.addAction(zoom_reset_action)  # type: ignore
    
    def _create_menu(self):
        """Create menu bar"""
        menubar = self.menuBar()
        if not menubar:
            return
        
        # File menu
        file_menu = menubar.addMenu("📁 File")  # type: ignore
        if not file_menu:
            return
        
        new_action = QAction("New Flow", self)
        new_action.triggered.connect(self._new_flow)  # type: ignore
        file_menu.addAction(new_action)  # type: ignore
        
        file_menu.addSeparator()  # type: ignore
        
        save_action = QAction("Save Flow", self)
        save_action.triggered.connect(self._save_flow)  # type: ignore
        file_menu.addAction(save_action)  # type: ignore
        
        load_action = QAction("Load Flow", self)
        load_action.triggered.connect(self._load_flow)  # type: ignore
        file_menu.addAction(load_action)  # type: ignore
        
        # Edit menu
        edit_menu = menubar.addMenu("✏️ Edit")  # type: ignore
        if edit_menu:
            undo_action = QAction("Undo", self)
            undo_action.setEnabled(False)
            edit_menu.addAction(undo_action)  # type: ignore
            
            redo_action = QAction("Redo", self)
            redo_action.setEnabled(False)
            edit_menu.addAction(redo_action)  # type: ignore
        
        # View menu
        view_menu = menubar.addMenu("👁️ View")  # type: ignore
        if view_menu:
            grid_action = QAction("Show Grid", self)
            grid_action.setCheckable(True)
            grid_action.triggered.connect(self._toggle_grid)  # type: ignore
            view_menu.addAction(grid_action)  # type: ignore
        
        # Help menu
        help_menu = menubar.addMenu("❓ Help")  # type: ignore
        if help_menu:
            about_action = QAction("About", self)
            about_action.triggered.connect(self._show_about)  # type: ignore
            help_menu.addAction(about_action)  # type: ignore
    
    def _start_drag(self, node_type: str):
        """Start drag operation"""
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(node_type)
        drag.setMimeData(mime_data)
        drag.exec(Qt.DropAction.CopyAction)
    
    def _configure_node(self, node: FlowNode):
        """Open configuration dialog for node"""
        dialog = NodeConfigDialog(node, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            config = dialog.get_config()
            node.set_config(config)
    
    def _add_start_node(self):
        """Add initial start node (only if not exists)"""
        # Check if start node already exists
        for node in self.scene.items():
            if isinstance(node, FlowNode) and getattr(node, 'node_type', None) == FlowNodeType.START:
                self.start_node = node
                return
        start_node = FlowNode(FlowNodeType.START, "Start", 100, 100)
        self.scene.addItem(start_node)
        self.nodes.append(start_node)
        self.start_node = start_node  # Save reference to start node
    
    def _save_flow(self):
        """Save flow to JSON"""
        from PyQt6.QtWidgets import QFileDialog
        
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Flow",
            "",
            "Flow Files (*.flow.json);;All Files (*)"
        )
        
        if filename:
            flow_data: Dict[str, Any] = {
                'version': '1.0',
                'created': datetime.now().isoformat(),
                'nodes': [node.to_dict() for node in self.scene.items() if isinstance(node, FlowNode)],
                'connections': []  # TODO: Implement connection serialization
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(flow_data, f, indent=2)
            
            print(f"✅ Flow saved to {filename}")
    
    def _load_flow(self):
        """Load flow from JSON"""
        from PyQt6.QtWidgets import QFileDialog
        
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Load Flow",
            "",
            "Flow Files (*.flow.json);;All Files (*)"
        )
        
        if filename:
            with open(filename, 'r', encoding='utf-8') as f:
                flow_data = json.load(f)
            
            # Clear existing
            self.scene.clear()
            self.nodes.clear()
            self.connections.clear()
            
            # Load nodes
            for node_data in flow_data.get('nodes', []):
                node = FlowNode(
                    node_data['type'],
                    node_data['title'],
                    node_data['x'],
                    node_data['y']
                )
                node.set_config(node_data.get('config', {}))
                self.scene.addItem(node)
                self.nodes.append(node)
            
            print(f"✅ Flow loaded from {filename}")
    
    def _run_flow(self):
        """Execute the flow"""
        print("▶️ Running flow...")
        # TODO: Implement flow execution
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(
            self,
            "Run Flow",
            "Flow execution will be implemented in integration phase.\n"
            "This will execute all nodes in sequence."
        )
    
    def _clear_canvas(self):
        """Clear all nodes"""
        from PyQt6.QtWidgets import QMessageBox
        
        reply = QMessageBox.question(
            self,
            "Clear Canvas",
            "Are you sure you want to clear all nodes?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.scene.clear()
            self.nodes.clear()
            self.connections.clear()
            self._add_start_node()
    
    def _reset_zoom(self):
        """Reset zoom to 100%"""
        self.view.resetTransform()
        self.view.zoom_factor = 1.0
    
    def _toggle_grid(self, checked: bool):
        """Toggle grid display"""
        # TODO: Implement grid
        pass
    
    def _new_flow(self):
        """Create new flow"""
        self._clear_canvas()
    
    def _show_about(self):
        """Show about dialog"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            "About Flow Editor",
            "🎯 Visual Flow Automation Editor\n\n"
            "A professional drag-and-drop automation builder\n"
            "similar to UiPath, Botpress, and BrowserFlow.\n\n"
            "Version 1.0\n"
            "© 2024"
        )
    
    def eventFilter(self, obj, event):
        from PyQt6.QtCore import QEvent
        # Record node move events
        if event.type() == QEvent.Type.GraphicsSceneMouseRelease:
            item = self.view.itemAt(event.scenePos().toPoint()) if hasattr(event, 'scenePos') else None
            if isinstance(item, FlowNode):
                pos = item.pos()
                self._record_action(f"Moved node '{item.title}' to ({int(pos.x())}, {int(pos.y())})")
        return super().eventFilter(obj, event)

    def _record_action(self, action: str):
        self.action_history.append(action)
        self.history_list.addItem(action)
        self.history_list.scrollToBottom()

    def add_nodes_from_flow_json(self, flow_json):
        # Xóa node cũ
        for item in self.scene.items():
            if isinstance(item, FlowNode) or isinstance(item, ConnectionLine):
                self.scene.removeItem(item)
        # Tạo node từ flow json
        node_map = {}
        self.start_node = None  # Khởi tạo thuộc tính start_node
        for node_data in flow_json:
            node_type = node_data.get('type', FlowNodeType.ACTION)
            title = node_data.get('label', node_data.get('id', ''))
            x = node_data.get('x', 100)
            y = node_data.get('y', 100)
            config = node_data.get('config', {})
            node = FlowNode(node_type, title, x, y, config=config)
            self.scene.addItem(node)
            node_map[node_data['id']] = node
            if node_type == 'start':
                self.start_node = node
        # Tạo connection
        for node_data in flow_json:
            src = node_map[node_data['id']]
            for dst_id in node_data.get('next', []):
                if dst_id in node_map:
                    dst = node_map[dst_id]
                    conn = FlowConnection(src, dst)
                    line = ConnectionLine(conn)
                    self.scene.addItem(line)
                    src.connections_from.append(conn)
                    dst.connections_to.append(conn)
                    conn.line_item = line
        # Auto layout force-directed cho đẹp
        # Use fruchterman_reingold if available, else fallback to force_directed
        # Removed broken auto-layout calls; layout should be handled by FlowEditorView or relevant class
