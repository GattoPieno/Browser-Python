"""
Visual Flow Editor - Drag and drop automation flow builder
"""
from PyQt6.QtCore import Qt, QPointF, QRectF, pyqtSignal, QMimeData
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, QLinearGradient,
    QPainterPath, QDrag, QPainterPathStroker
)
from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsItem,
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QToolBar, QMessageBox,
    QSplitter, QLabel, QFileDialog, QScrollArea,
    QStyle, QDialog, QRadioButton, QButtonGroup, QFrame
)
import json
import math
import time

from gui.styles import (
    PRIMARY, SUCCESS, DANGER, BG_DARK, BG_MEDIUM, CARD_BG,
    TEXT_PRIMARY, TEXT_SECONDARY, BORDER
)

from gui.widgets.log_panel import LogPanel


class BrowserSelectionDialog(QDialog):
    """Modern dialog for selecting browser type"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_browser = None
        self.setWindowTitle("Select Browser Type")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QWidget()
        header.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 {PRIMARY}, stop:1 #A855F7);
            border-radius: 0;
        """)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(24, 20, 24, 20)
        
        title = QLabel("🌐 Select Browser Type")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Choose the browser type for this action")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        
        # Content
        content = QWidget()
        content.setStyleSheet(f"background: {BG_DARK};")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(16)
        
        # Browser options
        self.button_group = QButtonGroup(self)
        
        # Empty Chrome option
        empty_chrome = self._create_browser_option(
            "🌐 Empty Chrome",
            "Start a clean Chrome browser with no extensions",
            "empty_chrome",
            "#4ADE80"
        )
        content_layout.addWidget(empty_chrome)
        
        # Telephone Try option
        telephone_try = self._create_browser_option(
            "📱 Telephone Try",
            "Launch browser with telephone emulation mode",
            "telephone_try",
            "#22D3EE"
        )
        content_layout.addWidget(telephone_try)
        
        # Standard Browser option
        standard = self._create_browser_option(
            "💻 Standard Browser",
            "Regular browser with default settings",
            "browser",
            "#3B82F6"
        )
        content_layout.addWidget(standard)
        
        content_layout.addStretch()
        
        layout.addWidget(content)
        
        # Footer buttons
        footer = QWidget()
        footer.setStyleSheet(f"""
            background: {BG_MEDIUM};
            border-top: 1px solid {BORDER};
        """)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(24, 16, 24, 16)
        footer_layout.setSpacing(12)
        
        footer_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setMinimumWidth(100)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: {BG_MEDIUM};
            }}
        """)
        cancel_btn.clicked.connect(self.reject)
        footer_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("Select")
        ok_btn.setMinimumHeight(40)
        ok_btn.setMinimumWidth(100)
        ok_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {PRIMARY}, stop:1 #A855F7);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: 700;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7C3AED, stop:1 {PRIMARY});
            }}
            QPushButton:disabled {{
                background: {BG_MEDIUM};
                color: {TEXT_SECONDARY};
            }}
        """)
        ok_btn.clicked.connect(self.accept)
        footer_layout.addWidget(ok_btn)
        
        layout.addWidget(footer)
    
    def _create_browser_option(self, title, description, value, color):
        """Create a browser option card"""
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background: {CARD_BG};
                border: 2px solid {BORDER};
                border-radius: 12px;
                padding: 16px;
            }}
            QFrame:hover {{
                border-color: {color};
                background: {BG_MEDIUM};
            }}
        """)
        
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Radio button
        radio = QRadioButton()
        radio.setStyleSheet(f"""
            QRadioButton::indicator {{
                width: 24px;
                height: 24px;
                border-radius: 12px;
                border: 2px solid {BORDER};
                background: {BG_DARK};
            }}
            QRadioButton::indicator:hover {{
                border-color: {color};
            }}
            QRadioButton::indicator:checked {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}, stop:1 {PRIMARY});
                border-color: {color};
            }}
        """)
        self.button_group.addButton(radio)
        radio.toggled.connect(lambda checked: self._on_option_selected(value) if checked else None)
        layout.addWidget(radio)
        
        # Icon
        icon_label = QLabel(title.split()[0])  # Get emoji
        icon_label.setFont(QFont("Segoe UI Emoji", 32))
        icon_label.setStyleSheet(f"color: {color};")
        layout.addWidget(icon_label)
        
        # Text content
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        
        title_label = QLabel(title.split(' ', 1)[1])  # Get text without emoji
        title_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {TEXT_PRIMARY};")
        text_layout.addWidget(title_label)
        
        desc_label = QLabel(description)
        desc_label.setFont(QFont("Segoe UI", 9))
        desc_label.setStyleSheet(f"color: {TEXT_SECONDARY};")
        desc_label.setWordWrap(True)
        text_layout.addWidget(desc_label)
        
        layout.addLayout(text_layout, 1)
        
        # Make frame clickable
        frame.mousePressEvent = lambda e: radio.setChecked(True)  # type: ignore
        
        return frame
    
    def _on_option_selected(self, value):
        """Handle option selection"""
        self.selected_browser = value
    
    def get_selected_browser(self):
        """Get the selected browser type"""
        return self.selected_browser


class NodeType:
    """Node types for flow"""
    # System
    START = "start"
    TERMINATE = "terminate"
    STOP = "stop"
    
    # Browser
    EMPTY_CHROME = "empty_chrome"
    TELEPHONE_TRY = "telephone_try"
    
    # Navigation
    NEW_TAB = "new_tab"
    ACTIVATE_TAB = "activate_tab"
    OPEN_URL = "open_url"
    CLOSE_TAB = "close_tab"
    GO_BACK = "go_back"
    GO_FORWARD = "go_forward"
    RELOAD_PAGE = "reload_page"
    
    # Mouse Actions
    CLICK = "click"
    PRESS_HOLD = "press_hold"
    MOUSE_MOVEMENT = "mouse_movement"
    HOLD_DRAG = "hold_drag"
    SCROLL = "scroll"
    DOUBLE_CLICK = "double_click"
    RIGHT_CLICK = "right_click"
    
    # Keyboard Actions
    PRESS_KEY = "press_key"
    TYPE_TEXT = "type_text"
    HOTKEY = "hotkey"
    PASTE = "paste"
    SELECT_ALL = "select_all"
    COPY = "copy"
    
    # Data Actions
    ELEMENT_EXISTS = "element_exists"
    MULTI_ELEMENT_EXISTS = "multi_element_exists"
    GET_URL = "get_url"
    GET_VALUE = "get_value"
    GET_ATTRIBUTE = "get_attribute"
    SELECT_DROPDOWN = "select_dropdown"
    RANDOM = "random"
    FILE_UPLOAD = "file_upload"
    DOWNLOAD_FILE = "download_file"
    HTTP = "http"
    WEBSOCKET = "websocket"
    FTP = "ftp"
    PROXY_SETUP = "proxy_setup"
    READ_FILE = "read_file"
    READ_VARIABLE = "read_variable"
    WRITE_FILE = "write_file"
    SET_VARIABLE = "set_variable"
    COOKIES = "cookies"
    SAVE_ASSETS = "save_assets"
    SPREADSHEET = "spreadsheet"
    INSERT_DATA = "insert_data"
    EXPORT_DATA = "export_data"
    IMPORT_DATA = "import_data"
    OPEN_AI = "open_ai"
    GEMINI = "gemini"
    GROK = "grok"
    TEXT_CLASSIFICATION = "text_classification"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    OCR = "ocr"
    CASE_PATH = "case_path"
    REGEXP = "regexp"
    IMAP = "imap"
    UPDATE_FIELD = "update_field"
    TWO_FA = "two_fa"
    
    # Other Actions
    BYPASS = "bypass"
    CMD = "cmd"
    LOG = "log"
    DISCONNECT = "disconnect"
    UPDATE_TAG = "update_tag"
    PROFILE_NOTE = "profile_note"
    IMAGE_SEARCH = "image_search"
    SCREENSHOT = "screenshot"
    CLIPBOARD = "clipboard"
    SWITCH_FRAME = "switch_frame"
    SWITCH_PAGE = "switch_page"
    SWITCH_EXTENSION = "switch_extension"
    TRIGGER_EXTENSION = "trigger_extension"
    DIALOG_ALERT = "dialog_alert"
    SLEEP = "sleep"
    EVAL = "eval"
    JAVASCRIPT = "javascript"
    LOOP = "loop"
    LOOP_V2 = "loop_v2"
    BREAK_LOOP = "break_loop"
    CONTINUE_LOOP = "continue_loop"
    TRY_CATCH = "try_catch"
    EMULATE = "emulate"
    COMMENT = "comment"
    STOP = "stop"
    SYSTEM_INFO = "system_info"
    RUN_PROGRAM = "run_program"
    KILL_PROCESS = "kill_process"
    USER_AGENT = "user_agent"
    SET_VIEWPORT = "set_viewport"
    NOTIFICATION = "notification"
    TIMER = "timer"
    EVENT_TRIGGER = "event_trigger"
    
    # Legacy/Compatibility
    CONDITION = "condition"
    WAIT_FOR_ELEMENT = "wait_for_element"
    EXTRACT_TEXT = "extract_text"
    EXECUTE_JS = "execute_js"
    SWITCH_TAB = "switch_tab"
    NAVIGATE_BACK = "navigate_back"
    NAVIGATE_FORWARD = "navigate_forward"
    REFRESH_PAGE = "refresh_page"
    GET_VARIABLE = "get_variable"
    HTTP_REQUEST = "http_request"
    SAVE_TO_FILE = "save_to_file"
    READ_FROM_FILE = "read_from_file"


class FlowNode(QGraphicsItem):
    def set_params(self, params):
        """Set or update node parameters."""
        if isinstance(params, dict):
            self.params.update(params)
        else:
            raise TypeError("params must be a dict")
    """A draggable node in the flow"""
    
    def __init__(self, node_type, title, x=0, y=0):
        super().__init__()
        self.node_type = node_type
        self.title = title
        self.width = 120
        self.height = 50
        self.connections = []  # List of connected nodes
        self.params = {}  # Node parameters
        
        # Colors based on type
        self.colors = {
            # System
            NodeType.START: "#10B981",  # Green
            NodeType.TERMINATE: "#EF4444",  # Red
            NodeType.STOP: "#DC2626",  # Dark Red
            
            # Browser
            NodeType.EMPTY_CHROME: "#4ADE80",  # Light Green
            NodeType.TELEPHONE_TRY: "#22D3EE",  # Cyan
            
            # Navigation
            NodeType.NEW_TAB: "#3B82F6",  # Blue
            NodeType.ACTIVATE_TAB: "#3B82F6",
            NodeType.OPEN_URL: "#3B82F6",
            NodeType.CLOSE_TAB: "#EF4444",  # Red
            NodeType.GO_BACK: "#6366F1",  # Indigo
            NodeType.GO_FORWARD: "#6366F1",
            NodeType.RELOAD_PAGE: "#8B5CF6",  # Purple
            
            # Mouse Actions
            NodeType.CLICK: "#3B82F6",  # Blue
            NodeType.PRESS_HOLD: "#6366F1",  # Indigo
            NodeType.MOUSE_MOVEMENT: "#8B5CF6",  # Purple
            NodeType.HOLD_DRAG: "#A855F7",  # Purple
            NodeType.SCROLL: "#3B82F6",  # Blue
            
            # Keyboard Actions
            NodeType.PRESS_KEY: "#06B6D4",  # Cyan
            NodeType.TYPE_TEXT: "#0EA5E9",  # Sky Blue
            
            # Data Actions
            NodeType.ELEMENT_EXISTS: "#14B8A6",  # Teal
            NodeType.MULTI_ELEMENT_EXISTS: "#14B8A6",
            NodeType.GET_URL: "#0891B2",  # Cyan
            NodeType.GET_VALUE: "#0891B2",
            NodeType.GET_ATTRIBUTE: "#0891B2",
            NodeType.SELECT_DROPDOWN: "#06B6D4",
            NodeType.RANDOM: "#F59E0B",  # Orange
            NodeType.FILE_UPLOAD: "#10B981",  # Green
            NodeType.HTTP: "#F97316",  # Orange
            NodeType.READ_FILE: "#10B981",
            NodeType.READ_VARIABLE: "#14B8A6",
            NodeType.WRITE_FILE: "#059669",
            NodeType.SET_VARIABLE: "#14B8A6",
            NodeType.COOKIES: "#F59E0B",
            NodeType.SAVE_ASSETS: "#10B981",
            NodeType.SPREADSHEET: "#059669",
            NodeType.INSERT_DATA: "#0891B2",
            NodeType.OPEN_AI: "#10B981",  # Green (OpenAI)
            NodeType.GEMINI: "#4285F4",  # Blue (Google)
            NodeType.GROK: "#000000",  # Black (X/Twitter)
            NodeType.CASE_PATH: "#F59E0B",
            NodeType.REGEXP: "#EC4899",  # Pink
            NodeType.IMAP: "#3B82F6",  # Blue (Email)
            NodeType.UPDATE_FIELD: "#0891B2",
            NodeType.TWO_FA: "#F59E0B",  # Orange
            
            # Other Actions
            NodeType.BYPASS: "#EF4444",  # Red
            NodeType.CMD: "#1F2937",  # Gray (Terminal)
            NodeType.LOG: "#6B7280",  # Gray
            NodeType.DISCONNECT: "#DC2626",  # Red
            NodeType.UPDATE_TAG: "#8B5CF6",  # Purple
            NodeType.PROFILE_NOTE: "#6366F1",  # Indigo
            NodeType.IMAGE_SEARCH: "#EC4899",  # Pink
            NodeType.SCREENSHOT: "#06B6D4",  # Cyan
            NodeType.CLIPBOARD: "#8B5CF6",  # Purple            NodeType.SWITCH_FRAME: "#3B82F6",  # Blue
            NodeType.SWITCH_PAGE: "#3B82F6",
            NodeType.SWITCH_EXTENSION: "#8B5CF6",
            NodeType.TRIGGER_EXTENSION: "#A855F7",
            NodeType.DIALOG_ALERT: "#F59E0B",  # Orange
            NodeType.SLEEP: "#6366F1",  # Purple
            NodeType.EVAL: "#EC4899",  # Pink
            NodeType.JAVASCRIPT: "#F59E0B",  # Orange (JS)
            NodeType.LOOP: "#8B5CF6",  # Purple
            NodeType.LOOP_V2: "#A855F7",  # Purple
            NodeType.BREAK_LOOP: "#DC2626",  # Red
            NodeType.EMULATE: "#14B8A6",  # Teal
            NodeType.COMMENT: "#6B7280",  # Gray
            
            # Legacy/Compatibility
            NodeType.CONDITION: "#F59E0B",  # Orange
            NodeType.WAIT_FOR_ELEMENT: "#8B5CF6",  # Purple
            NodeType.EXTRACT_TEXT: "#06B6D4",  # Cyan
            NodeType.EXECUTE_JS: "#EC4899",  # Pink
            NodeType.SWITCH_TAB: "#3B82F6",  # Blue
            NodeType.NAVIGATE_BACK: "#6366F1",
            NodeType.NAVIGATE_FORWARD: "#6366F1",
            NodeType.REFRESH_PAGE: "#8B5CF6",
            NodeType.GET_VARIABLE: "#14B8A6",
            NodeType.HTTP_REQUEST: "#F59E0B",
            NodeType.SAVE_TO_FILE: "#10B981",
            NodeType.READ_FROM_FILE: "#10B981",
        }
        
        self.setPos(x, y)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        
        # Enable smooth animations
        self.setCacheMode(QGraphicsItem.CacheMode.DeviceCoordinateCache)
        
        # Draw nodes on top of connections
        self.setZValue(1)
        
        self.is_hovered = False
        self.connection_mode = False
        
        # Animation properties for smooth scaling
        self.scale_factor = 1.0
        self.target_scale = 1.0
    
    def boundingRect(self):
        return QRectF(-self.width/2, -self.height/2, self.width, self.height)
    
    def paint(self, painter, option, widget):
        # Enable ALL anti-aliasing modes for crisp rendering
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.setRenderHint(QPainter.RenderHint.LosslessImageRendering, True)
        painter.setRenderHint(QPainter.RenderHint.VerticalSubpixelPositioning, True)
        
        # Create gradient
        gradient = QLinearGradient(0, -self.height/2, 0, self.height/2)
        base_color = QColor(self.colors.get(self.node_type, PRIMARY))
        
        if self.isSelected():
            gradient.setColorAt(0, base_color.lighter(120))
            gradient.setColorAt(1, base_color)
            border_width = 3
        elif self.is_hovered:
            gradient.setColorAt(0, base_color.lighter(110))
            gradient.setColorAt(1, base_color)
            border_width = 2
        else:
            gradient.setColorAt(0, base_color)
            gradient.setColorAt(1, base_color.darker(110))
            border_width = 2
        
        # Draw rounded rectangle with high quality
        painter.setBrush(QBrush(gradient))
        
        # Use high quality pen with join/cap for smooth edges
        pen = QPen(QColor("#1F2937"), border_width)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        
        rect = QRectF(-self.width/2, -self.height/2, self.width, self.height)
        painter.drawRoundedRect(rect, 10, 10)  # Increased radius for smoother look
        
        # Draw icon/emoji with antialiasing
        painter.setPen(QPen(QColor("white")))
        icon_font = QFont("Segoe UI Emoji", 16)
        icon_font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
        painter.setFont(icon_font)
        icon_rect = QRectF(-self.width/2, -self.height/2 + 5, self.width, 20)
        
        icons = {
            # System
            NodeType.START: "▶️",
            NodeType.TERMINATE: "⏹️",
            NodeType.STOP: "🛑",
            
            # Browser
            NodeType.EMPTY_CHROME: "🌐",
            NodeType.TELEPHONE_TRY: "📱",
            
            # Navigation
            NodeType.NEW_TAB: "➕",
            NodeType.ACTIVATE_TAB: "🔘",
            NodeType.OPEN_URL: "🌐",
            NodeType.CLOSE_TAB: "❌",
            NodeType.GO_BACK: "◀️",
            NodeType.GO_FORWARD: "▶️",
            NodeType.RELOAD_PAGE: "🔄",
            
            # Mouse Actions
            NodeType.CLICK: "👆",
            NodeType.PRESS_HOLD: "👇",
            NodeType.MOUSE_MOVEMENT: "🖱️",
            NodeType.HOLD_DRAG: "✊",
            NodeType.SCROLL: "📜",
            
            # Keyboard Actions
            NodeType.PRESS_KEY: "⏎",
            NodeType.TYPE_TEXT: "⌨️",
            
            # Data Actions
            NodeType.ELEMENT_EXISTS: "🔍",
            NodeType.MULTI_ELEMENT_EXISTS: "🔎",
            NodeType.GET_URL: "🔗",
            NodeType.GET_VALUE: "📊",
            NodeType.GET_ATTRIBUTE: "🏷️",
            NodeType.SELECT_DROPDOWN: "📋",
            NodeType.RANDOM: "🎲",
            NodeType.FILE_UPLOAD: "📤",
            NodeType.HTTP: "🌐",
            NodeType.READ_FILE: "�",
            NodeType.READ_VARIABLE: "📥",
            NodeType.WRITE_FILE: "💾",
            NodeType.SET_VARIABLE: "📦",
            NodeType.COOKIES: "🍪",
            NodeType.SAVE_ASSETS: "💾",
            NodeType.SPREADSHEET: "📊",
            NodeType.INSERT_DATA: "📝",
            NodeType.OPEN_AI: "🤖",
            NodeType.GEMINI: "✨",
            NodeType.GROK: "🐦",
            NodeType.CASE_PATH: "🔀",
            NodeType.REGEXP: "🔤",
            NodeType.IMAP: "📧",
            NodeType.UPDATE_FIELD: "✏️",
            NodeType.TWO_FA: "🔐",
            
            # Other Actions
            NodeType.BYPASS: "🚫",
            NodeType.CMD: "💻",
            NodeType.LOG: "📝",
            NodeType.DISCONNECT: "🔌",
            NodeType.UPDATE_TAG: "🏷️",
            NodeType.PROFILE_NOTE: "📝",
            NodeType.IMAGE_SEARCH: "🖼️",
            NodeType.SCREENSHOT: "📸",
            NodeType.CLIPBOARD: "📋",
            NodeType.SWITCH_FRAME: "🖼️",
            NodeType.SWITCH_PAGE: "📄",
            NodeType.SWITCH_EXTENSION: "🧩",
            NodeType.TRIGGER_EXTENSION: "⚡",
            NodeType.DIALOG_ALERT: "⚠️",
            NodeType.SLEEP: "⏱️",
            NodeType.EVAL: "⚙️",
            NodeType.JAVASCRIPT: "📜",
            NodeType.LOOP: "🔄",
            NodeType.LOOP_V2: "🔁",
            NodeType.BREAK_LOOP: "🔓",
            NodeType.EMULATE: "🎭",
            NodeType.COMMENT: "💬",
            
            # Legacy/Compatibility
            NodeType.CONDITION: "🔀",
            NodeType.WAIT_FOR_ELEMENT: "⏳",
            NodeType.EXTRACT_TEXT: "📝",
            NodeType.EXECUTE_JS: "⚡",
            NodeType.SWITCH_TAB: "🔄",
            NodeType.NAVIGATE_BACK: "◀️",
            NodeType.NAVIGATE_FORWARD: "▶️",
            NodeType.REFRESH_PAGE: "🔄",
            NodeType.GET_VARIABLE: "📥",
            NodeType.HTTP_REQUEST: "🌐",
            NodeType.SAVE_TO_FILE: "💾",
            NodeType.READ_FROM_FILE: "📂",
        }
        
        painter.drawText(icon_rect, Qt.AlignmentFlag.AlignCenter, icons.get(self.node_type, "•"))
        
        # Draw title with high quality text rendering
        text_font = QFont("Segoe UI", 9, QFont.Weight.Bold)
        text_font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
        text_font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
        painter.setFont(text_font)
        
        # Add subtle shadow for text depth
        painter.setPen(QPen(QColor(0, 0, 0, 80)))
        shadow_rect = QRectF(-self.width/2 + 1, self.height/2 - 19, self.width, 15)
        painter.drawText(shadow_rect, Qt.AlignmentFlag.AlignCenter, self.title)
        
        # Draw main text
        painter.setPen(QPen(QColor("white")))
        text_rect = QRectF(-self.width/2, self.height/2 - 20, self.width, 15)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.title)
        
        # Draw connection points with anti-aliasing - ALWAYS visible for clarity
        # Output point (right) - GREEN with glow, larger and labeled
        painter.setBrush(QBrush(QColor("#34D399")))  # Green for output
        pen = QPen(QColor("#10B981"), 3.5)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawEllipse(QPointF(self.width/2, 0), 9, 9)
        # OUT label
        out_font = QFont("Segoe UI", 7, QFont.Weight.Bold)
        painter.setFont(out_font)
        painter.setPen(QPen(QColor("#34D399")))
        painter.drawText(QPointF(self.width/2 + 12, 4), "OUT")

        # Input point (left) - BLUE with glow, larger and labeled
        painter.setBrush(QBrush(QColor("#3B82F6")))  # Blue for input
        pen = QPen(QColor("#2563EB"), 3.5)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawEllipse(QPointF(-self.width/2, 0), 9, 9)
        # IN label
        painter.setFont(out_font)
        painter.setPen(QPen(QColor("#3B82F6")))
        painter.drawText(QPointF(-self.width/2 - 28, 4), "IN")
    
    def hoverEnterEvent(self, event):
        self.is_hovered = True
        self.target_scale = 1.05
        self.update()
        super().hoverEnterEvent(event)
    
    def hoverLeaveEvent(self, event):
        self.is_hovered = False
        self.target_scale = 1.0
        self.update()
        super().hoverLeaveEvent(event)
    
    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            # Update all connections smoothly when node moves
            for connection in self.connections:
                if connection.scene():  # Make sure connection is still in scene
                    connection.update_path()
        elif change == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            # Update connections while dragging for smooth animation
            for connection in self.connections:
                if connection.scene():
                    connection.prepareGeometryChange()
        return super().itemChange(change, value)
    
    def get_output_point(self):
        """Get the output connection point in scene coordinates"""
        return self.scenePos() + QPointF(self.width/2, 0)
    
    def get_input_point(self):
        """Get the input connection point in scene coordinates"""
        return self.scenePos() + QPointF(-self.width/2, 0)
    
    def mouseDoubleClickEvent(self, event):
        """Edit node parameters on double click"""
        if self.scene() and hasattr(self.scene().views()[0].parent(), 'edit_node'):
            self.scene().views()[0].parent().edit_node(self)  # type: ignore
    
    def to_dict(self):
        """Convert node to dictionary for saving"""
        return {
            'type': self.node_type,
            'title': self.title,
            'x': self.pos().x(),
            'y': self.pos().y(),
            'params': self.params
        }


class Connection(QGraphicsItem):
    """A connection line between nodes - color based on start connector type"""
    
    def __init__(self, start_node, end_node, is_from_output=True):
        super().__init__()
        self.start_node = start_node
        self.end_node = end_node
        self.is_from_output = is_from_output
        
        # Add to nodes' connection lists
        start_node.connections.append(self)
        end_node.connections.append(self)
        
        # Make selectable but disable selection visualization
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, False)
        
        # Draw on top layer but below selections
        self.setZValue(0)
        
        # Disable cache for dynamic updates
        self.setCacheMode(QGraphicsItem.CacheMode.NoCache)
        
        self._path = QPainterPath()
        self._arrow_path = QPainterPath()
        self.update_path()
    
    def boundingRect(self):
        """Return bounding rectangle for this item"""
        return self._path.boundingRect().adjusted(-10, -10, 10, 10)
    
    def shape(self):
        """Return shape for collision detection"""
        stroker = QPainterPathStroker()
        stroker.setWidth(10)
        return stroker.createStroke(self._path)
    
    def paint(self, painter, option, widget):
        """Custom paint method to draw connection smoothly"""
        # Disable Qt's default selection rectangle/outline
        option.state &= ~QStyle.StateFlag.State_Selected
        
        # Enable all antialiasing and smoothing for perfect lines
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.LosslessImageRendering, True)
        
        # Color based on connector type
        # 🟢 Output (right) → Green
        # 🔴 Input (left) → Red
        base_color = "#34D399" if self.is_from_output else "#EF4444"
        
        # Change appearance when selected
        if self.isSelected():
            line_color = QColor("#60EFFF")  # Cyan when selected (both types)
            arrow_color = QColor("#60EFFF")
            line_width = 4  # Thicker when selected
        else:
            line_color = QColor(base_color)
            arrow_color = QColor(base_color)
            line_width = 3
        
        pen = QPen(line_color, line_width)
        pen.setStyle(Qt.PenStyle.SolidLine)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCosmetic(False)
        
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(self._path)        # Draw arrow head in same color
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(arrow_color))
        painter.drawPath(self._arrow_path)
    
    def update_path(self):
        """Update the path when nodes move - optimized for smooth animation"""
        # Skip update if not visible
        if not self.isVisible():
            return
            
        # Notify graphics system that geometry is about to change
        self.prepareGeometryChange()
        
        start = self.start_node.get_output_point()
        end = self.end_node.get_input_point()
        
        # Create curved path for the line
        self._path = QPainterPath()
        self._path.moveTo(start)
        
        # Control points for bezier curve
        dx = end.x() - start.x()
        ctrl_offset = max(abs(dx) * 0.5, 50)
        
        ctrl1 = QPointF(start.x() + ctrl_offset, start.y())
        ctrl2 = QPointF(end.x() - ctrl_offset, end.y())
        
        self._path.cubicTo(ctrl1, ctrl2, end)
        
        # Create arrow head
        self._create_arrow(end, ctrl2)
        
        # Force update
        self.update()
    
    def _create_arrow(self, end_point, ctrl_point):
        """Create arrow head polygon"""
        # Calculate angle
        dx = end_point.x() - ctrl_point.x()
        dy = end_point.y() - ctrl_point.y()
        angle = math.atan2(dy, dx)
        
        # Arrow size
        arrow_size = 12
        arrow_angle = math.pi / 6
        
        # Arrow points
        p1 = end_point
        p2 = QPointF(
            end_point.x() - arrow_size * math.cos(angle - arrow_angle),
            end_point.y() - arrow_size * math.sin(angle - arrow_angle)
        )
        p3 = QPointF(
            end_point.x() - arrow_size * math.cos(angle + arrow_angle),
            end_point.y() - arrow_size * math.sin(angle + arrow_angle)
        )
        
        # Create arrow as closed path
        self._arrow_path = QPainterPath()
        self._arrow_path.moveTo(p1)
        self._arrow_path.lineTo(p2)
        self._arrow_path.lineTo(p3)
        self._arrow_path.closeSubpath()
    
    def remove(self):
        """Remove this connection from nodes and scene"""
        # Remove from nodes' connection lists
        if self in self.start_node.connections:
            self.start_node.connections.remove(self)
        if self in self.end_node.connections:
            self.end_node.connections.remove(self)
        
        # Remove from scene
        if self.scene():
            self.scene().removeItem(self)
    
    def mousePressEvent(self, event):
        """Handle mouse press for deleting connection"""
        if event.button() == Qt.MouseButton.LeftButton and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            # Ctrl + Click to delete
            self.remove()
        else:
            super().mousePressEvent(event)


class TempConnectionLine(QGraphicsItem):
    """Temporary connection line shown while dragging - optimized for smooth rendering"""
    
    def __init__(self, start_point, is_from_output=True):
        super().__init__()
        self.start_point = start_point
        self.end_point = start_point
        self.is_from_output = is_from_output
        self.setZValue(0)
        
        # Disable caching for real-time updates
        self.setCacheMode(QGraphicsItem.CacheMode.NoCache)
        
        # Set color based on connector type
        # 🟢 Output (right) → Green
        # 🔴 Input (left) → Red
        color = "#34D399" if is_from_output else "#EF4444"
        
        # Pre-create pen to avoid recreation on each paint
        self._pen = QPen(QColor(color), 3)
        self._pen.setStyle(Qt.PenStyle.SolidLine)
        self._pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        self._pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        self._pen.setCosmetic(False)  # Allow scaling for smoother lines
        
        # Cache the path
        self._cached_path = QPainterPath()
        self._needs_path_update = True
    
    def set_end_point(self, point):
        """Update end point and mark for repaint"""
        if point == self.end_point:
            return  # Skip if no change
        
        self.prepareGeometryChange()
        self.end_point = point
        self._needs_path_update = True
        self.update()
    
    def boundingRect(self):
        """Return bounding rectangle with padding"""
        extra = 100  # Increased padding for safety
        min_x = min(self.start_point.x(), self.end_point.x())
        min_y = min(self.start_point.y(), self.end_point.y())
        max_x = max(self.start_point.x(), self.end_point.x())
        max_y = max(self.start_point.y(), self.end_point.y())
        
        return QRectF(
            min_x - extra,
            min_y - extra,
            max_x - min_x + 2 * extra,
            max_y - min_y + 2 * extra
        )
    
    def shape(self):
        """Return shape for better hit detection"""
        stroker = QPainterPathStroker()
        stroker.setWidth(10)
        return stroker.createStroke(self._get_path())
    
    def _get_path(self):
        """Get or create the bezier path"""
        if self._needs_path_update:
            self._cached_path = QPainterPath()
            self._cached_path.moveTo(self.start_point)
            
            # Calculate control points for smooth curve
            dx = self.end_point.x() - self.start_point.x()
            dy = self.end_point.y() - self.start_point.y()
            
            # Adaptive control offset based on distance
            distance = math.sqrt(dx * dx + dy * dy)
            ctrl_offset = max(min(abs(dx) * 0.5, distance * 0.4), 50)
            
            ctrl1 = QPointF(self.start_point.x() + ctrl_offset, self.start_point.y())
            ctrl2 = QPointF(self.end_point.x() - ctrl_offset, self.end_point.y())
            
            self._cached_path.cubicTo(ctrl1, ctrl2, self.end_point)
            self._needs_path_update = False
        
        return self._cached_path
    
    def paint(self, painter, option, widget):
        """Draw the temporary connection line - optimized"""
        # Enable all antialiasing and smoothing
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.LosslessImageRendering, True)
        
        # Simple single color - just green, no blue
        pen = QPen(QColor("#34D399"), 3)  # Pure green
        pen.setStyle(Qt.PenStyle.SolidLine)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCosmetic(False)
        
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        # Draw the cached path with stroking for smooth edges
        painter.drawPath(self._get_path())


class FlowGraphicsView(QGraphicsView):
    def mouseDoubleClickEvent(self, event):
        item = self.itemAt(event.pos())
        if item is None:
            # Double-clicked empty canvas: show NewTabDialog
            parent_widget = self.parent()
            from gui.visual_flow_editor import VisualFlowEditor
            while parent_widget and not isinstance(parent_widget, VisualFlowEditor):
                parent_widget = parent_widget.parent()
            if parent_widget and hasattr(parent_widget, 'add_node'):
                try:
                    from gui.modal.new_tab_dialog import NewTabDialog
                except ImportError:
                    return
                dlg = NewTabDialog(parent_widget)
                if dlg.exec() == QDialog.DialogCode.Accepted:
                    # Add New Tab node at double-click position
                    scene_pos = self.mapToScene(event.position().toPoint()) if hasattr(event, 'position') else self.mapToScene(event.pos())
                    parent_widget.add_node('new_tab', '➕ New Tab', scene_pos.x(), scene_pos.y())
        else:
            # If double-clicked a node, open node edit dialog
            parent_widget = self.parent()
            from gui.visual_flow_editor import VisualFlowEditor
            while parent_widget and not isinstance(parent_widget, VisualFlowEditor):
                parent_widget = parent_widget.parent()
            if parent_widget and hasattr(parent_widget, 'edit_node'):
                parent_widget.edit_node(item)
        super().mouseDoubleClickEvent(event)
    """Custom graphics view for flow editor - optimized for smooth interaction"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Enable MAXIMUM quality rendering - no more jagged edges
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        self.setRenderHint(QPainter.RenderHint.LosslessImageRendering, True)
        self.setRenderHint(QPainter.RenderHint.VerticalSubpixelPositioning, True)
        
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Optimized viewport update for smooth dragging
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.SmartViewportUpdate)
        
        # Enable smooth scrolling
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        
        # Optimization flags for better performance
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontAdjustForAntialiasing, False)
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontSavePainterState, True)
        
        # Use OpenGL if available for hardware acceleration
        try:
            from PyQt6.QtOpenGLWidgets import QOpenGLWidget
            gl_widget = QOpenGLWidget()
            self.setViewport(gl_widget)
        except:
            pass  # OpenGL not available, use default
        
        # Panning
        self.panning = False
        self.pan_start = QPointF()
        
        # Connection drawing
        self.connecting = False
        self.connection_start_node = None
        self.connection_start_is_output = True  # Track if started from output or input
        self.temp_connection = None
        
        # Throttle updates with timer instead of counter
        self.last_update_time = 0
        self.min_update_interval = 16  # ~60 FPS (milliseconds)
        
        # Mouse tracking
        self.setMouseTracking(True)
        
        # Space bar panning
        self.space_panning = False
        self.space_pan_start = None
        
        # Enable drag & drop
        self.setAcceptDrops(True)
    
    def dragEnterEvent(self, event):
        """Handle drag enter - accept if it's a node from palette"""
        if event.mimeData().hasText():
            event.acceptProposedAction()
            self.setCursor(Qt.CursorShape.DragCopyCursor)
        else:
            event.ignore()
    
    def dragMoveEvent(self, event):
        """Handle drag move - show where node will be placed"""
        if event.mimeData().hasText():
            event.acceptProposedAction()
            self.setCursor(Qt.CursorShape.DragCopyCursor)
        else:
            event.ignore()
    
    def dragLeaveEvent(self, event):
        """Handle drag leave - reset cursor"""
        self.setCursor(Qt.CursorShape.ArrowCursor)
    
    def dropEvent(self, event):
        """Handle drop - create node at drop position"""
        self.setCursor(Qt.CursorShape.ArrowCursor)
        
        if event.mimeData().hasText():
            # Parse node type and title
            data = event.mimeData().text()
            parts = data.split('|')
            if len(parts) == 2:
                node_type, title = parts
                
                # Get drop position in scene coordinates (PyQt6 uses position() instead of pos())
                scene_pos = self.mapToScene(event.position().toPoint())
                
                # Get parent editor widget
                parent_widget = self.parent()
                while parent_widget and not isinstance(parent_widget, VisualFlowEditor):
                    parent_widget = parent_widget.parent()
                
                if parent_widget:
                    # Add node at drop position
                    parent_widget.add_node(node_type, title, scene_pos.x(), scene_pos.y())
                
                event.acceptProposedAction()
        else:
            event.ignore()
    
    def keyPressEvent(self, event):
        """Handle keyboard events - Delete key to remove selected items, Space for panning"""
        if event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
            # Enable space panning mode
            if not self.space_panning:
                self.space_panning = True
                self.setCursor(Qt.CursorShape.OpenHandCursor)
                event.accept()
                return
        elif event.key() == Qt.Key.Key_Delete or event.key() == Qt.Key.Key_Backspace:
            # Get all selected items
            selected_items = self.scene().selectedItems()
            
            for item in selected_items:
                if isinstance(item, Connection):
                    # Remove connection
                    item.remove()
                    
                    # Also remove from parent widget's connection list
                    parent_widget = self.parent()
                    while parent_widget and not isinstance(parent_widget, VisualFlowEditor):
                        parent_widget = parent_widget.parent()
                    if parent_widget and item in parent_widget.connections:
                        parent_widget.connections.remove(item)
                        
                elif isinstance(item, FlowNode):
                    # Remove node and all its connections
                    for connection in item.connections[:]:  # Copy list to avoid modification during iteration
                        connection.remove()
                        
                        # Remove from parent widget
                        parent_widget = self.parent()
                        while parent_widget and not isinstance(parent_widget, VisualFlowEditor):
                            parent_widget = parent_widget.parent()
                        if parent_widget and connection in parent_widget.connections:
                            parent_widget.connections.remove(connection)
                    
                    # Remove node from scene
                    self.scene().removeItem(item)
                    
                    # Remove from parent widget's node list
                    parent_widget = self.parent()
                    while parent_widget and not isinstance(parent_widget, VisualFlowEditor):
                        parent_widget = parent_widget.parent()
                    if parent_widget and item in parent_widget.nodes:
                        parent_widget.nodes.remove(item)
        else:
            super().keyPressEvent(event)
    
    def keyReleaseEvent(self, event):
        """Handle key release - disable space panning"""
        if event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
            self.space_panning = False
            self.space_pan_start = None
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
        else:
            super().keyReleaseEvent(event)
    
    def wheelEvent(self, event):
        """Smooth zoom with mouse wheel"""
        # Smaller zoom factor for smoother animation
        zoom_factor = 1.1
        
        # Clamp zoom level to prevent extreme zoom
        current_scale = self.transform().m11()
        
        if event.angleDelta().y() > 0:
            # Zoom in
            if current_scale < 3.0:  # Max zoom in
                self.scale(zoom_factor, zoom_factor)
        else:
            # Zoom out
            if current_scale > 0.3:  # Max zoom out
                self.scale(1/zoom_factor, 1/zoom_factor)
        
        event.accept()
    
    def mousePressEvent(self, event):
        if self.space_panning:
            # Space + Left click to pan
            if event.button() == Qt.MouseButton.LeftButton:
                self.space_pan_start = event.pos()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                event.accept()
                return
        # Left mouse button panning on empty canvas
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.pos())
            if item is None:
                self.panning = True
                self.pan_start = event.pos()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                event.accept()
                return
        if event.button() == Qt.MouseButton.MiddleButton:
            self.panning = True
            self.pan_start = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        elif event.button() == Qt.MouseButton.RightButton:
            # Start connection mode
            item = self.itemAt(event.pos())
            if isinstance(item, FlowNode):
                self.connecting = True
                self.connection_start_node = item
                self.setCursor(Qt.CursorShape.CrossCursor)
                # Determine if user clicked on input or output point
                scene_pos = self.mapToScene(event.pos())
                output_point = item.get_output_point()
                input_point = item.get_input_point()
                # Check distance to determine which connector was clicked
                dist_to_output = (scene_pos - output_point).manhattanLength()
                dist_to_input = (scene_pos - input_point).manhattanLength()
                # Allow connection from BOTH input and output
                is_output_click = dist_to_output < dist_to_input
                # Store which type we started from
                self.connection_start_is_output = is_output_click
                # Disable scene updates during drag for smoother performance
                self.setUpdatesEnabled(False)
                # Create temporary connection line from the clicked connector
                if is_output_click:
                    start_point = output_point
                else:
                    start_point = input_point
                self.temp_connection = TempConnectionLine(start_point, is_output_click)
                self.scene().addItem(self.temp_connection)
                # Re-enable updates
                self.setUpdatesEnabled(True)
        else:
            super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        if self.space_panning and self.space_pan_start:
            # Pan with space + drag
            from PyQt6.QtCore import QPointF
            delta = QPointF(event.pos()) - QPointF(self.space_pan_start)
            self.space_pan_start = event.pos()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - int(delta.x()))
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - int(delta.y()))
            event.accept()
            return
        if self.panning:
            from PyQt6.QtCore import QPointF
            delta = QPointF(event.pos()) - QPointF(self.pan_start)
            self.pan_start = event.pos()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - int(delta.x()))
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - int(delta.y()))
            event.accept()
            return
        elif self.connecting and self.temp_connection:
            # Time-based throttling for smooth 60 FPS updates
            current_time = time.time() * 1000  # Convert to milliseconds
            
            if current_time - self.last_update_time >= self.min_update_interval:
                end_point = self.mapToScene(event.pos())
                self.temp_connection.set_end_point(end_point)
                self.last_update_time = current_time
        else:
            super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        if self.space_panning and event.button() == Qt.MouseButton.LeftButton:
            # End space panning
            self.space_pan_start = None
            self.setCursor(Qt.CursorShape.OpenHandCursor)  # Back to open hand when space still held
            event.accept()
            return
        if self.panning and event.button() == Qt.MouseButton.LeftButton:
            self.panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        if event.button() == Qt.MouseButton.MiddleButton:
            self.panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
        elif event.button() == Qt.MouseButton.RightButton and self.connecting:
            # Reset timer
            self.last_update_time = 0
            # Remove temporary connection line
            if self.temp_connection:
                self.scene().removeItem(self.temp_connection)
                self.temp_connection = None
            # End connection mode
            item = self.itemAt(event.pos())
            if isinstance(item, FlowNode) and item != self.connection_start_node:
                # Pass connector type for color: green (output) or red (input)
                connection = Connection(
                    self.connection_start_node, 
                    item,
                    is_from_output=self.connection_start_is_output
                )
                self.scene().addItem(connection)
                # Notify parent widget
                parent_widget = self.parent()
                while parent_widget and not isinstance(parent_widget, VisualFlowEditor):
                    parent_widget = parent_widget.parent()
                if parent_widget:
                    parent_widget.connections.append(connection)
            self.connecting = False
            self.connection_start_node = None
            self.connection_start_is_output = True
            self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            super().mouseReleaseEvent(event)


class VisualFlowEditor(QWidget):
    run_flow_signal = pyqtSignal()
    stop_flow = pyqtSignal()
    reset_zoom = pyqtSignal()
    flow_saved = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.nodes = []
        self.connections = []
        self.previous_node = None  # For connecting nodes in real-time
        self.current_runner = None  # Reference to current FlowRunner
        self.flow_thread = None  # Reference to execution thread
        self.log_panel = LogPanel()
        self.log_panel.hide()  # Hide by default, show only when running
        self.flow_data = {}  # Ensure flow_data always exists
        self._init_ui()
    
    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel - Node palette
        left_panel = self._create_node_palette()
        splitter.addWidget(left_panel)
        
        # Center - Canvas
        canvas_widget = QWidget()
        canvas_layout = QVBoxLayout(canvas_widget)
        canvas_layout.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar
        toolbar = self._create_toolbar()
        canvas_layout.addWidget(toolbar)
        
        # Graphics view
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(-2000, -2000, 4000, 4000)
        self.scene.setBackgroundBrush(QBrush(QColor(BG_DARK)))
        
        # Optimize scene rendering for smooth animations
        self.scene.setItemIndexMethod(QGraphicsScene.ItemIndexMethod.BspTreeIndex)  # Better for mixed static/dynamic
        self.scene.setBspTreeDepth(10)  # Optimize tree depth
        
        self.view = FlowGraphicsView(self)
        self.view.setScene(self.scene)
        self.view.setStyleSheet(f"""
            QGraphicsView {{
                border: 2px solid {BORDER};
                border-radius: 8px;
                background: {BG_DARK};
            }}
        """)
        canvas_layout.addWidget(self.view)
        
        # Add log panel
        canvas_layout.addWidget(self.log_panel)
        
        splitter.addWidget(canvas_widget)
        
        # Set splitter sizes
        splitter.setSizes([250, 1000])
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
        
        # 🆕 Start with empty canvas (no default Start node)
        # User can add nodes via drag & drop or real-time recording
    
    def _create_node_palette(self):
        """Create the left panel with draggable nodes"""
        panel = QWidget()
        panel.setMaximumWidth(300)
        panel.setStyleSheet(f"""
            QWidget {{
                background: {BG_MEDIUM};
                border-right: 2px solid {BORDER};
            }}
        """)
        
        # Scroll area for all nodes
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical {
                border: none;
                background: rgba(0,0,0,0.1);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255,255,255,0.2);
                border-radius: 5px;
            }
        """)
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        title = QLabel("🎨 Node Palette")
        title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; padding: 8px;")
        layout.addWidget(title)
        
        # === Browser - Special Card Design ===
        layout.addWidget(self._create_category_label("🌐 Browser"))
        
        # Create special browser selection card
        browser_card = QWidget()
        browser_card.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {PRIMARY}, stop:1 #A855F7);
                border-radius: 12px;
                padding: 16px;
            }}
        """)
        browser_card_layout = QVBoxLayout(browser_card)
        browser_card_layout.setContentsMargins(16, 16, 16, 16)
        browser_card_layout.setSpacing(12)
        
        # Card title
        browser_title = QLabel("Select Browser Type")
        browser_title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        browser_title.setStyleSheet("color: white; padding: 0;")
        browser_card_layout.addWidget(browser_title)
        
        # Browser options as compact buttons
        browser_options = [
            ("🌐", "Empty Chrome", "#4ADE80"),
            ("📱", "Telephone Try", "#22D3EE"),
            ("💻", "Browser", "#3B82F6")
        ]
        
        for emoji, name, color in browser_options:
            btn = QPushButton(f"{emoji} {name}")
            btn.setMinimumHeight(42)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: rgba(255, 255, 255, 0.95);
                    color: #1F2937;
                    border: 2px solid rgba(255, 255, 255, 0.3);
                    border-radius: 8px;
                    padding: 10px 14px;
                    text-align: left;
                    font-weight: 700;
                    font-size: 10pt;
                }}
                QPushButton:hover {{
                    background: white;
                    border-color: {color};
                }}
                QPushButton:pressed {{
                    background: {color};
                    color: white;
                    border-color: {color};
                }}
            """)
            
            # Enable drag & drop for browser buttons
            btn.browser_name = name  # type: ignore
            
            def make_browser_mouse_press(browser_name):
                def browser_mouse_press(event):
                    if event.button() == Qt.MouseButton.LeftButton:
                        btn.drag_start_position = event.pos()  # type: ignore
                    QPushButton.mousePressEvent(btn, event)
                return browser_mouse_press
            
            def make_browser_mouse_move(browser_name):
                def browser_mouse_move(event):
                    if not (event.buttons() & Qt.MouseButton.LeftButton):
                        return
                    if (event.pos() - btn.drag_start_position).manhattanLength() < 10:  # type: ignore
                        return
                    
                    # Determine node type based on browser name
                    if browser_name == "Empty Chrome":
                        node_type = NodeType.EMPTY_CHROME
                    elif browser_name == "Telephone Try":
                        node_type = NodeType.TELEPHONE_TRY
                    else:
                        node_type = NodeType.EMPTY_CHROME
                    
                    # Start drag
                    drag = QDrag(btn)
                    mime_data = QMimeData()
                    mime_data.setText(f"{node_type}|{emoji} {browser_name}")
                    drag.setMimeData(mime_data)
                    
                    # Create semi-transparent pixmap
                    pixmap = btn.grab()
                    painter = QPainter(pixmap)
                    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
                    painter.fillRect(pixmap.rect(), QColor(0, 0, 0, 180))
                    painter.end()
                    
                    drag.setPixmap(pixmap)
                    drag.setHotSpot(event.pos())
                    drag.exec(Qt.DropAction.CopyAction)
                return browser_mouse_move
            
            btn.mousePressEvent = make_browser_mouse_press(name)  # type: ignore
            btn.mouseMoveEvent = make_browser_mouse_move(name)  # type: ignore
            
            btn.clicked.connect(lambda checked, n=name: self._add_browser_node_direct(n))
            browser_card_layout.addWidget(btn)
        
        layout.addWidget(browser_card)
        
        # === Navigation ===
        layout.addWidget(self._create_category_label("🧭 Navigation"))
        nav_nodes = [
            ("➕ New Tab", NodeType.NEW_TAB),
            ("🔘 Activate Tab", NodeType.ACTIVATE_TAB),
            ("🌐 Open URL", NodeType.OPEN_URL),
            ("❌ Close Tab", NodeType.CLOSE_TAB),
            ("◀️ Go Back", NodeType.GO_BACK),
            ("▶️ Go Forward", NodeType.GO_FORWARD),
            ("🔄 Reload Page", NodeType.RELOAD_PAGE),
        ]
        for title, node_type in nav_nodes:
            layout.addWidget(self._create_node_button(title, node_type))
        
        # === Mouse Actions ===
        layout.addWidget(self._create_category_label("🖱️ Mouse"))
        mouse_nodes = [
            ("👆 Click", NodeType.CLICK),
            ("👇 Press & Hold", NodeType.PRESS_HOLD),
            ("🖱️ Mouse Movement", NodeType.MOUSE_MOVEMENT),
            ("✊ Hold & Drag", NodeType.HOLD_DRAG),
            ("📜 Scroll", NodeType.SCROLL),
        ]
        for title, node_type in mouse_nodes:
            layout.addWidget(self._create_node_button(title, node_type))
        
        # === Keyboard ===
        layout.addWidget(self._create_category_label("⌨️ Keyboard"))
        keyboard_nodes = [
            ("⏎ Press Key", NodeType.PRESS_KEY),
            ("⌨️ Type Text", NodeType.TYPE_TEXT),
        ]
        for title, node_type in keyboard_nodes:
            layout.addWidget(self._create_node_button(title, node_type))
        
        # === Data Actions ===
        layout.addWidget(self._create_category_label("📊 Data"))
        data_nodes = [
            ("🔍 Element Exists", NodeType.ELEMENT_EXISTS),
            ("🔎 Multi Element Exists", NodeType.MULTI_ELEMENT_EXISTS),
            ("🔗 Get URL", NodeType.GET_URL),
            ("📊 Get Value", NodeType.GET_VALUE),
            ("🏷️ Get Attribute", NodeType.GET_ATTRIBUTE),
            ("📋 Select Dropdown", NodeType.SELECT_DROPDOWN),
            ("🎲 Random", NodeType.RANDOM),
            ("📤 File Upload", NodeType.FILE_UPLOAD),
            ("🌐 HTTP", NodeType.HTTP),
            ("📄 Read File", NodeType.READ_FILE),
            ("📥 Read Variable", NodeType.READ_VARIABLE),
            ("💾 Write File", NodeType.WRITE_FILE),
            ("📦 Set Variable", NodeType.SET_VARIABLE),
            ("🍪 Cookies", NodeType.COOKIES),
            ("💾 Save Assets", NodeType.SAVE_ASSETS),
            ("📊 Spreadsheet", NodeType.SPREADSHEET),
            ("📝 Insert Data", NodeType.INSERT_DATA),
            ("🤖 OpenAI", NodeType.OPEN_AI),
            ("✨ Gemini", NodeType.GEMINI),
            ("🐦 Grok", NodeType.GROK),
            ("🔀 Case Path", NodeType.CASE_PATH),
            ("🔤 RegExp", NodeType.REGEXP),
            ("📧 IMAP (Read Mail)", NodeType.IMAP),
            ("✏️ Update Field", NodeType.UPDATE_FIELD),
            ("🔐 Two FA", NodeType.TWO_FA),
        ]
        for title, node_type in data_nodes:
            layout.addWidget(self._create_node_button(title, node_type))
        
        # === Control Flow ===
        layout.addWidget(self._create_category_label("🔄 Control Flow"))
        control_nodes = [
            ("🔀 Condition", NodeType.CONDITION),
            ("🔄 Loop", NodeType.LOOP),
            ("🔁 Loop V2", NodeType.LOOP_V2),
            ("🔓 Break Loop", NodeType.BREAK_LOOP),
            ("⏱️ Sleep", NodeType.SLEEP),
            ("⏳ Wait For Element", NodeType.WAIT_FOR_ELEMENT),
        ]
        for title, node_type in control_nodes:
            layout.addWidget(self._create_node_button(title, node_type))
        
        # === Other Actions ===
        layout.addWidget(self._create_category_label("🔧 Other"))
        other_nodes = [
            ("🚫 Bypass", NodeType.BYPASS),
            ("💻 CMD", NodeType.CMD),
            ("📝 Log", NodeType.LOG),
            ("🔌 Disconnect", NodeType.DISCONNECT),
            ("🏷️ Update Tag", NodeType.UPDATE_TAG),
            ("📝 Profile Note", NodeType.PROFILE_NOTE),
            ("🖼️ Image Search", NodeType.IMAGE_SEARCH),
            ("📸 Screenshot", NodeType.SCREENSHOT),
            ("📋 Clipboard", NodeType.CLIPBOARD),
            ("🖼️ Switch Frame", NodeType.SWITCH_FRAME),
            ("📄 Switch Page", NodeType.SWITCH_PAGE),
            ("🧩 Switch Extension", NodeType.SWITCH_EXTENSION),
            ("⚡ Trigger Extension", NodeType.TRIGGER_EXTENSION),
            ("⚠️ Dialog/Alert", NodeType.DIALOG_ALERT),
            ("⚙️ Eval", NodeType.EVAL),
            ("📜 JavaScript", NodeType.JAVASCRIPT),
            ("🎭 Emulate", NodeType.EMULATE),
            ("💬 Comment", NodeType.COMMENT),
        ]
        for title, node_type in other_nodes:
            layout.addWidget(self._create_node_button(title, node_type))
        
        # === System ===
        layout.addWidget(self._create_category_label("⚙️ System"))
        system_nodes = [
            ("⏹️ Terminate", NodeType.TERMINATE),
            ("🛑 Stop", NodeType.STOP),
        ]
        for title, node_type in system_nodes:
            layout.addWidget(self._create_node_button(title, node_type))
        
        layout.addStretch()
        
        # Help text
        help_text = QLabel(
            "💡 Tips:\n"
            "• Click button to add node\n"
            "• Drag nodes to move\n"
            "• Right-click drag to connect\n"
            "• Double-click node to edit\n"
            "• Ctrl+Click line to delete\n"
            "• Scroll to zoom\n"
            "• Middle-click to pan"
        )
        help_text.setStyleSheet(f"""
            color: {TEXT_SECONDARY};
            font-size: 9pt;
            padding: 12px;
            background: {BG_DARK};
            border-radius: 6px;
            border: 1px solid {BORDER};
        """)
        help_text.setWordWrap(True)
        layout.addWidget(help_text)
        
        scroll.setWidget(content)
        
        main_layout = QVBoxLayout(panel)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        
        return panel
    
    def _create_category_label(self, text):
        """Create a category label"""
        label = QLabel(text)
        label.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        label.setStyleSheet(f"""
            color: {TEXT_SECONDARY};
            padding: 8px 4px 4px 4px;
            background: transparent;
        """)
        return label
    
    def _create_node_button(self, title, node_type):
        """Create a draggable node button"""
        btn = QPushButton(title)
        btn.setMinimumHeight(36)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 6px 8px;
                text-align: left;
                font-weight: 600;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: {PRIMARY};
                color: white;
                border-color: {PRIMARY};
            }}
        """)
        
        # Store node info for drag & drop
        btn.node_type = node_type  # type: ignore
        btn.node_title = title  # type: ignore
        
        # Enable drag & drop
        btn.setAcceptDrops(False)  # Button doesn't accept drops
        
        # Override mouse events for drag & drop
        def mousePressEvent(event):
            if event.button() == Qt.MouseButton.LeftButton:
                btn.drag_start_position = event.pos()  # type: ignore
            QPushButton.mousePressEvent(btn, event)
        
        def mouseMoveEvent(event):
            if not (event.buttons() & Qt.MouseButton.LeftButton):
                return
            if (event.pos() - btn.drag_start_position).manhattanLength() < 10:  # type: ignore
                return
            
            # Start drag operation
            drag = QDrag(btn)
            mime_data = QMimeData()
            mime_data.setText(f"{node_type}|{title}")
            drag.setMimeData(mime_data)
            
            # Create a semi-transparent drag pixmap for better visual feedback
            pixmap = btn.grab()
            # Make it slightly transparent
            painter = QPainter(pixmap)
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
            painter.fillRect(pixmap.rect(), QColor(0, 0, 0, 180))
            painter.end()
            
            drag.setPixmap(pixmap)
            drag.setHotSpot(event.pos())
            
            # Execute drag
            drag.exec(Qt.DropAction.CopyAction)
        
        btn.mousePressEvent = mousePressEvent  # type: ignore
        btn.mouseMoveEvent = mouseMoveEvent  # type: ignore
        
        # Also keep click functionality
        btn.clicked.connect(lambda: self._handle_node_button_click(node_type, title))
        
        return btn
    
    def _handle_node_button_click(self, node_type, title):
        """Handle node button click - for browser nodes or regular add"""
        if node_type in [NodeType.EMPTY_CHROME, NodeType.TELEPHONE_TRY]:
            self._add_browser_node()
        else:
            self.add_node(node_type, title)
    
    def _add_browser_node(self):
        """Add browser node with selection dialog"""
        dialog = BrowserSelectionDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            browser_type = dialog.get_selected_browser()
            if browser_type:
                # Map browser type to node type and title
                if browser_type == 'empty_chrome':
                    node_type = NodeType.EMPTY_CHROME
                    title = "🌐 Empty Chrome"
                elif browser_type == 'telephone_try':
                    node_type = NodeType.TELEPHONE_TRY
                    title = "📱 Telephone Try"
                elif browser_type == 'browser':
                    node_type = NodeType.EMPTY_CHROME  # Use empty chrome as base
                    title = "💻 Standard Browser"
                
                # Add node and set browser type parameter
                node = self.add_node(node_type, title)
                node.params['browser_type'] = browser_type
    
    def _add_browser_node_direct(self, browser_name):
        """Add browser node directly without dialog"""
        # Map browser name to node type and parameters
        if browser_name == "Empty Chrome":
            node_type = NodeType.EMPTY_CHROME
            title = "🌐 Empty Chrome"
            browser_type = 'empty_chrome'
        elif browser_name == "Telephone Try":
            node_type = NodeType.TELEPHONE_TRY
            title = "📱 Telephone Try"
            browser_type = 'telephone_try'
        elif browser_name == "Browser":
            node_type = NodeType.EMPTY_CHROME
            title = "💻 Browser"
            browser_type = 'browser'
        else:
            return
        
        # Add node and set browser type parameter
        node = self.add_node(node_type, title)
        node.params['browser_type'] = browser_type
    
    def _create_toolbar(self):
        """Create toolbar with actions"""
        toolbar = QToolBar()
        toolbar.setStyleSheet(f"""
            QToolBar {{
                background: {BG_MEDIUM};
                border-bottom: 2px solid {BORDER};
                padding: 8px;
                spacing: 8px;
            }}
            QToolBar QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }}
            QToolBar QPushButton:hover {{
                background: {SUCCESS};
            }}
        """)
        
        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(self.save_flow)
        toolbar.addWidget(save_btn)

        load_btn = QPushButton("📂 Load")
        load_btn.clicked.connect(self.load_flow)
        toolbar.addWidget(load_btn)

        toolbar.addSeparator()

        run_btn = QPushButton("▶️ Run")
        run_btn.clicked.connect(self.run_flow)
        toolbar.addWidget(run_btn)

        self.stop_btn = QPushButton("⏹️ Stop")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_flow_execution)
        toolbar.addWidget(self.stop_btn)

        toolbar.addSeparator()

        clear_btn = QPushButton("🗑️ Clear All")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DANGER};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: #DC2626;
            }}
        """)
        clear_btn.clicked.connect(self.clear_flow)
        toolbar.addWidget(clear_btn)

        toolbar.addSeparator()

        zoom_in_btn = QPushButton("🔍+ Zoom In")
        zoom_in_btn.clicked.connect(lambda: self.view.scale(1.2, 1.2))
        toolbar.addWidget(zoom_in_btn)

        zoom_out_btn = QPushButton("🔍- Zoom Out")
        zoom_out_btn.clicked.connect(lambda: self.view.scale(0.8, 0.8))
        toolbar.addWidget(zoom_out_btn)

        zoom_reset_btn = QPushButton("🔍 Reset Zoom")
        zoom_reset_btn.clicked.connect(self.reset_zoom)
        toolbar.addWidget(zoom_reset_btn)

        toolbar.addSeparator()

        export_btn = QPushButton("📤 Export to Workflow")
        export_btn.clicked.connect(self.export_to_workflow)
        toolbar.addWidget(export_btn)

        return toolbar
    
    def add_node(self, node_type, title, x=None, y=None):
        """Add a new node to the canvas"""
        # Map string node_type to NodeType constant if needed
        if isinstance(node_type, str):
            # Try to map to NodeType constant
            node_type_lower = node_type.lower()
            for attr in dir(NodeType):
                if not attr.startswith("__"):
                    value = getattr(NodeType, attr)
                    if isinstance(value, str) and value.lower() == node_type_lower:
                        node_type = value
                        break
        if x is None:
            # Place at center of view
            center = self.view.mapToScene(self.view.viewport().rect().center())
            x = center.x()
            y = center.y()
        # Ensure x and y are not None before converting to int
        x_val = int(x) if x is not None else 0
        y_val = int(y) if y is not None else 0
        node = FlowNode(node_type, title, x_val, y_val)
        # Compose tooltip with params and duration if present
        tooltip = title
        if hasattr(node, 'params') and node.params:
            details = []
            for k, v in node.params.items():
                if k == 'duration':
                    details.append(f"⏱️ Thời gian: {v:.2f} giây")
                else:
                    details.append(f"{k}: {v}")
            tooltip += "\n" + "\n".join(details)
        node.setToolTip(tooltip)
        self.scene.addItem(node)

        self.nodes.append(node)
        return node
    
    def edit_node(self, node):
        node_type = node.node_type

        if node_type == "new_tab":
            from gui.modal.new_tab_dialog import NewTabDialog
            dialog = NewTabDialog(parent=self, data=node.params)
        elif node_type in ["image_search", "IMAGE_SEARCH", "ImageSearch"]:
            from gui.modal.image_search_dialog import ImageSearchDialog
            dialog = ImageSearchDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)
        elif node_type == "activate_tab":
            from gui.modal.activate_tab_dialog import ActivateTabDialog
            dialog = ActivateTabDialog(parent=self, data=node.params)
        elif node_type == "open_url":
            from gui.modal.open_url_dialog import OpenUrlDialog
            dialog = OpenUrlDialog(data=node.params, parent=self)
            if dialog.exec():
                params = dialog.get_data()
                # Ensure URL has http/https prefix
                url = params.get('url', '').strip()
                if url and not url.lower().startswith(('http://', 'https://')):
                    params['url'] = 'https://' + url
                node.params = params
                if hasattr(self, 'flow_data') and 'nodes' in self.flow_data:
                    node_id = node.node_id if hasattr(node, 'node_id') else self.nodes.index(node)
                    self.update_node_params(node_id, node.params)
                print(f"[DEBUG] Saved params for {getattr(node, 'title', self.nodes.index(node))}: {node.params}")
        elif node_type == "close_tab":
            from gui.modal.close_tab_dialog import CloseTabDialog
            dialog = CloseTabDialog(parent=self, data=node.params)
        elif node_type == "go_back":
            from gui.modal.go_back_dialog import GoBackDialog
            dialog = GoBackDialog(parent=self, data=node.params)
        elif node_type == "reload_page":
            from gui.modal.reload_page_dialog import ReloadPageDialog
            dialog = ReloadPageDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)
        elif node_type == "go_forward":
            from gui.modal.go_forward_dialog import GoForwardDialog
            dialog = GoForwardDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "click":
            from gui.modal.click_dialog import ClickDialog
            dialog = ClickDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "press_hold":
            from gui.modal.press_hold_dialog import PressHoldDialog
            dialog = PressHoldDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "hold_drag":
            from gui.modal.hold_drag_dialog import HoldDragDialog
            dialog = HoldDragDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "scroll":
            from gui.modal.scroll_dialog import ScrollDialog
            dialog = ScrollDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "mouse_movement":
            from gui.modal.mouse_movement_dialog import MouseMovementDialog
            dialog = MouseMovementDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "press_key":
            from gui.modal.press_key_dialog import PressKeyDialog
            dialog = PressKeyDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "type_text":
            from gui.modal.type_text_dialog import TypeTextDialog
            dialog = TypeTextDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "element_exists":
            from gui.modal.element_exists_dialog import ElementExistsDialog
            dialog = ElementExistsDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "multi_element_exists":
            from gui.modal.multi_element_exists_dialog import MultiElementExistsDialog
            dialog = MultiElementExistsDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "get_url":
            from gui.modal.get_url_dialog import GetUrlDialog
            dialog = GetUrlDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "get_value":
            from gui.modal.get_value_dialog import GetValueDialog
            dialog = GetValueDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "get_attribute":
            from gui.modal.get_attribute_dialog import GetAttributeDialog
            dialog = GetAttributeDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "select_dropdown":
            from gui.modal.select_dropdown_dialog import SelectDropdownDialog
            dialog = SelectDropdownDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "random":
            from gui.modal.random_dialog import RandomDialog
            dialog = RandomDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "file_upload":
            from gui.modal.file_upload_dialog import FileUploadDialog
            dialog = FileUploadDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "http":
            from gui.modal.http_dialog import HttpDialog
            dialog = HttpDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "read_file":
            from gui.modal.read_file_dialog import ReadFileDialog
            dialog = ReadFileDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "read_variable":
            from gui.modal.read_variable_dialog import ReadVariableDialog
            dialog = ReadVariableDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "write_file":
            from gui.modal.write_file_dialog import WriteFileDialog
            dialog = WriteFileDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "set_variable":
            from gui.modal.set_variable_dialog import SetVariableDialog
            dialog = SetVariableDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "cookies":
            from gui.modal.cookies_dialog import CookiesDialog
            dialog = CookiesDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "save_assets":
            from gui.modal.save_assets_dialog import SaveAssetsDialog
            dialog = SaveAssetsDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)



        elif node_type == "spreadsheet":
            from gui.modal.spreadsheet_dialog import SpreadsheetDialog
            dialog = SpreadsheetDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "insert_data":
            from gui.modal.insert_data_dialog import InsertDataDialog
            dialog = InsertDataDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "open_ai":
            from gui.modal.open_ai_dialog import OpenAIDialog
            dialog = OpenAIDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "gemini":
            from gui.modal.gemini_dialog import GeminiDialog
            dialog = GeminiDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "grok":
            from gui.modal.grok_dialog import GrokDialog
            dialog = GrokDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "regexp":
            from gui.modal.regexp_dialog import RegexpDialog
            dialog = RegexpDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "case_path":
            from gui.modal.case_path_dialog import CasePathDialog
            dialog = CasePathDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "imap":
            from gui.modal.imap_dialog import ImapDialog
            dialog = ImapDialog(parent=self)


        elif node_type == "update_field":
            from gui.modal.update_field_dialog import UpdateFieldDialog
            dialog = UpdateFieldDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "update_tag":
            from gui.modal.update_tag_dialog import UpdateTagDialog
            dialog = UpdateTagDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "profile_note":
            from gui.modal.profile_note_dialog import ProfileNoteDialog
            dialog = ProfileNoteDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "screenshot":
            from gui.modal.screenshot_dialog import ScreenshotDialog
            dialog = ScreenshotDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "clipboard":
            from gui.modal.clipboard_dialog import ClipboardDialog
            dialog = ClipboardDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "switch_frame":
            from gui.modal.switch_frame_dialog import SwitchFrameDialog
            dialog = SwitchFrameDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "switch_page":
            from gui.modal.switch_page_dialog import SwitchPageDialog
            dialog = SwitchPageDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "switch_extension":
            from gui.modal.switch_extension_dialog import SwitchExtensionDialog
            dialog = SwitchExtensionDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "trigger_extension":
            from gui.modal.trigger_extension_dialog import TriggerExtensionDialog
            dialog = TriggerExtensionDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "dialog_alert":
            from gui.modal.dialog_alert_dialog import DialogAlertDialog
            dialog = DialogAlertDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "eval":
            from gui.modal.eval_dialog import EvalDialog
            dialog = EvalDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "javascript":
            from gui.modal.javascript_dialog import JavaScriptDialog
            dialog = JavaScriptDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "emulate":
            from gui.modal.emulate_dialog import EmulateDialog
            dialog = EmulateDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "comment":
            from gui.modal.comment_dialog import CommentDialog
            dialog = CommentDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "terminate":
            from gui.modal.terminate_dialog import TerminateDialog
            dialog = TerminateDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "two_fa":
            from gui.modal.two_fa_dialog import TwoFADialog
            dialog = TwoFADialog(parent=self)

        elif node_type == "condition":
            from gui.modal.condition_dialog import ConditionDialog
            dialog = ConditionDialog(parent=self)

        elif node_type == "loop":
            from gui.modal.loop_dialog import LoopDialog
            dialog = LoopDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "loop_v2":
            from gui.modal.loop_v2_dialog import LoopV2Dialog
            dialog = LoopV2Dialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "break_loop":
            from gui.modal.break_loop_dialog import BreakLoopDialog
            dialog = BreakLoopDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "sleep":
            from gui.modal.sleep_dialog import SleepDialog
            dialog = SleepDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "wait_for_element":
            from gui.modal.wait_for_element_dialog import WaitForElementDialog
            dialog = WaitForElementDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "bypass":
            from gui.modal.bypass_dialog import BypassDialog
            dialog = BypassDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)



        elif node_type == "cmd":
            from gui.modal.cmd_dialog import CmdDialog
            dialog = CmdDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "log":
            from gui.modal.log_dialog import LogDialog
            dialog = LogDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "disconnect":
            from gui.modal.disconnect_dialog import DisconnectDialog
            dialog = DisconnectDialog(parent=self)
            if hasattr(dialog, "set_data"):
                dialog.set_data(node.params)

        elif node_type == "stop":
            from gui.modal.stop_dialog import StopDialog
            dialog = StopDialog(parent=self, data=node.params)

        else:
            print(f"Không tìm thấy dialog cho node: {node_type}")
            return

        # Show dialog and save result
        if dialog.exec():
            new_data = dialog.get_data()
            node.set_params(new_data)
            # Update flow_data if available
            if hasattr(self, 'flow_data') and 'nodes' in self.flow_data:
                node_id = node.node_id if hasattr(node, 'node_id') else self.nodes.index(node)
                self.update_node_params(node_id, new_data)
            print(f"[DEBUG] Saved params for node {getattr(node, 'title', self.nodes.index(node))}: {new_data}")

    def update_node_params(self, node_id, params):
        if hasattr(self, 'flow_data') and 'nodes' in self.flow_data:
            for node in self.flow_data['nodes']:
                if node.get('id') == node_id or self.nodes.index(node) == node_id:
                    node['params'] = params
                    return
    
    def save_flow(self):
        """Save flow to JSON file"""
        filename, _ = QFileDialog.getSaveFileName(self, "Save Flow", "", "JSON Files (*.json)")
        if filename:
            data = {
                'nodes': [node.to_dict() for node in self.nodes],
                'connections': []
            }
            
            # Save connections
            seen_connections = set()
            for node in self.nodes:
                for connection in node.connections:
                    conn_id = (id(connection.start_node), id(connection.end_node))
                    if conn_id not in seen_connections:
                        seen_connections.add(conn_id)
                        data['connections'].append({
                            'from': self.nodes.index(connection.start_node),
                            'to': self.nodes.index(connection.end_node)
                        })
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            QMessageBox.information(self, "Saved", f"Flow saved to:\n{filename}")
            self.flow_saved.emit(filename)
    
    def load_flow(self):
        """Load flow from JSON file"""
        filename, _ = QFileDialog.getOpenFileName(self, "Load Flow", "", "JSON Files (*.json)")
        if filename:
            self.clear_flow(confirm=False)
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Load nodes
            for node_data in data['nodes']:
                node = self.add_node(
                    node_data['type'],
                    node_data['title'],
                    node_data['x'],
                    node_data['y']
                )
                node.params = node_data.get('params', {})
            
            # Load connections
            for conn_data in data['connections']:
                start_node = self.nodes[conn_data['from']]
                end_node = self.nodes[conn_data['to']]
                connection = Connection(start_node, end_node)
                self.scene.addItem(connection)
                self.connections.append(connection)
            
            QMessageBox.information(self, "Loaded", f"Flow loaded from:\n{filename}")
    
    def clear_flow(self, confirm=True):
        """Clear all nodes and connections"""
        if confirm:
            reply = QMessageBox.question(
                self, "Clear Flow",
                "Are you sure you want to clear the entire flow?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        # Clear connections from nodes first
        for node in self.nodes:
            node.connections.clear()
        
        # Clear scene and lists
        self.scene.clear()
        self.nodes.clear()
        self.connections.clear()
        
        # Hide log panel when clearing flow
        self.log_panel.hide()
        
        # 🆕 Canvas cleared - no default nodes added
        # Let user build flow from scratch or via recording
    
    def export_to_workflow(self):
        """Export flow to executable workflow format"""
        # Convert visual flow to workflow steps
        workflow = {
            'name': 'Visual Flow Workflow',
            'description': 'Generated from visual flow editor',
            'steps': []
        }
        
        # Start from START node and traverse
        start_nodes = [n for n in self.nodes if n.node_type == NodeType.START]
        if not start_nodes:
            QMessageBox.warning(self, "No Start Node", "Flow must have a START node")
            return
        
        visited = set()
        self._traverse_and_export(start_nodes[0], workflow['steps'], visited)
        
        # Save workflow
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Workflow", "", "JSON Files (*.json)"
        )
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(workflow, f, indent=2)       
            QMessageBox.information(self, "Exported", f"Workflow exported to:\n{filename}")
    
    def _traverse_and_export(self, node, steps, visited):
        """Recursively traverse flow and export to steps"""
        if id(node) in visited:
            return
        visited.add(id(node))
        
        # Convert node to step
        if node.node_type != NodeType.START:
            step = {
                'type': 'action',
                'description': node.title
            }
            
            if node.node_type == NodeType.OPEN_URL:
                step['action'] = 'navigate'
                step['url'] = node.params.get('url', '')
            elif node.node_type == NodeType.CLICK:
                step['action'] = 'click'
                step['selector' ]= node.params.get('selector', '')
            elif node.node_type == NodeType.TYPE_TEXT:
                step['action'] = 'type'
                step['selector' ]= node.params.get('selector', '')
                step['value' ]= node.params.get('text', '')
            elif node.node_type == NodeType.SLEEP:
                step['type'] = 'wait'
                step['duration'] = node.params.get('duration', 1.0)
            elif node.node_type == NodeType.LOOP:
                step['type'] = 'loop'
                step['iterations'] = node.params.get('iterations', 1)
                step['actions'] = []
            
            steps.append(step)
        
        # Find next nodes
        for connection in node.connections:
            if connection.start_node == node:
                self._traverse_and_export(connection.end_node, steps, visited)

    def run_flow(self):
        """Run the visual flow using FlowRunner"""
        try:
            # Collect nodes and connections data
            nodes_data = self.collect_nodes()
            connections_data = self.collect_connections()

            print(f"[DEBUG] All nodes data before run: {nodes_data}")

            if not nodes_data:
                QMessageBox.warning(self, "No Nodes", "Flow must have at least one node to run.")
                return

            # Check if there's a browser node to start with
            has_browser_node = any(node['type'] in ['empty_chrome', 'open_url', 'new_tab']
                                 for node in nodes_data)
            if not has_browser_node:
                reply = QMessageBox.question(
                    self, "No Browser Node",
                    "Flow doesn't have a browser node (Empty Chrome/Open URL/New Tab).\n"
                    "This may cause issues. Continue anyway?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

            # Disable run button during execution
            self.stop_btn.setEnabled(True)
            # Note: run_flow_signal can be connected to disable run button if needed

            # Show log panel as a separate window
            self.show_log_panel_window()
            self.log_panel.clear_logs()  # Clear previous logs

            # Import and run FlowRunner in a separate thread to avoid blocking UI
            from engine.runner import FlowRunner
            import threading

            def run_flow_thread():
                try:
                    runner = FlowRunner(nodes_data, connections_data, self.log_message, self.log_panel)
                    self.current_runner = runner  # Store reference for stopping
                    runner.start()
                except Exception as e:
                    self.log_message(f"❌ Flow execution error: {str(e)}")
                finally:
                    # Re-enable buttons
                    self.stop_btn.setEnabled(False)
                    self.current_runner = None
                    # Hide log panel after execution completes
                    self.log_panel.hide()

            # Start execution in background thread
            self.flow_thread = threading.Thread(target=run_flow_thread, daemon=True)
            self.flow_thread.start()

        except Exception as e:
            QMessageBox.critical(self, "Execution Error", f"Failed to start flow: {str(e)}")
            self.stop_btn.setEnabled(False)

    def stop_flow_execution(self):
        """Stop the currently running flow"""
        if hasattr(self, 'current_runner') and self.current_runner:
            self.current_runner.stop()
            self.log_message("⏹️ Flow stopped by user")
            self.stop_btn.setEnabled(False)
            # Hide log panel when stopping
            self.log_panel.hide()

    def collect_nodes(self):
        """Collect nodes data in format required by FlowRunner"""
        nodes_data = []
        for idx, node in enumerate(self.nodes):
            node_data = {
                'id': str(idx),  # Use index as ID
                'type': node.node_type,
                'title': node.title,
                'params': getattr(node, 'params', {})
            }
            if node.node_type == "open_url":
                print(f"[DEBUG] Node {idx} OPEN_URL params: {node_data['params']}")
            nodes_data.append(node_data)
        return nodes_data

    def collect_connections(self):
        """Collect connections data in format required by FlowRunner"""
        connections_data = []
        seen_connections = set()

        for connection in self.connections:
            # Use node indices as IDs
            from_idx = self.nodes.index(connection.start_node)
            to_idx = self.nodes.index(connection.end_node)

            conn_id = (from_idx, to_idx)
            if conn_id not in seen_connections:
                seen_connections.add(conn_id)
                connections_data.append({
                    'from': str(from_idx),
                    'to': str(to_idx)
                })

        return connections_data

    def log_message(self, message):
        """Log message to console and potentially to UI"""
        print(message)
        # TODO: Add UI logging widget if needed
    
    def show_log_panel_window(self):
        """Show log panel as a separate window"""
        self.log_panel.setParent(None)
        self.log_panel.setWindowFlag(Qt.WindowType.Window)
        self.log_panel.show()
        self.log_panel.raise_()
        self.log_panel.activateWindow()
