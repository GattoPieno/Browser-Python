"""
Refreshed, attractive MainWindow UI for Antidetect Browser.

Design goals:
- Clean, card-like layout with clear typographic hierarchy
- Dark background + vivid cyan accent + white text for contrast
- Toolbar with icons & shortcuts, search, responsive table, detail card
- Accessible spacing, tooltips and status updates
"""
from __future__ import annotations

from typing import Optional, List

from PyQt6.QtCore import Qt, QSize, QPoint
from PyQt6.QtGui import QAction, QIcon, QKeySequence, QFont
from PyQt6.QtWidgets import (
    QWidget,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QToolBar,
    QLineEdit,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QAbstractItemView,
    QDialog,
    QSplitter,
    QHeaderView,
    QTextEdit,
    QFrame,
    QMenu,
    QStatusBar,
    QSizePolicy,
    QStyle,
    QCheckBox,
    QTabWidget,
    QComboBox,
)

from database.db import Database, Profile
from gui.profile_dialog import ProfileDialog
from gui.proxy_panel import ProxyPanel
from gui.enterprise_dashboard import EnterpriseDashboard
from gui.unified_recorder_panel import UnifiedRecorderPanel
from gui.unified_flow_editor import UnifiedFlowEditor
from browser.profile_manager import BrowserManager
from automation.recorder import AutomationRecorder
from automation.player import AutomationPlayer
from gui.styles import (
    PRIMARY, DANGER, SUCCESS,
    BG_DARK, BG_MEDIUM, BG_LIGHT, CARD_BG, CARD_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    BORDER, BORDER_LIGHT,
    GRADIENT_PRIMARY, GRADIENT_SUCCESS, GRADIENT_DANGER,
)

# Import with type: ignore to suppress type checker warnings
from gui.styles import style_message_box  # type: ignore

def std_icon(parent: QWidget, sp: QStyle.StandardPixmap) -> QIcon:
    try:
        style = parent.style()
        if style:
            return style.standardIcon(sp)
        return QIcon()
    except Exception:
        return QIcon()

def get_icon(parent: QWidget, name: str, sp: QStyle.StandardPixmap | None = None) -> QIcon:
    ic = QIcon.fromTheme(name)
    if not ic.isNull():
        return ic
    if sp is not None:
        ic = std_icon(parent, sp)
        if not ic.isNull():
            return ic
    return QIcon()

class MainWindow(QMainWindow):
    """Main window with modern, high-contrast UI."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("🔐 Antidetect Browser Manager — Modern UI")
        
        # Set minimum size to prevent layout breaking
        self.setMinimumSize(1200, 700)
        
        # Set initial size (larger screens)
        self.resize(1400, 900)

        self.db = Database()
        self.browser_manager = BrowserManager()
        self.automation_recorder = AutomationRecorder()
        self.automation_player = AutomationPlayer()
        self.active_drivers = {}  # Store active browser drivers by profile_id

        self._all_profiles: List[Profile] = []
        self._displayed_profiles: List[Profile] = []

        # 🚀 Start FastAPI Real-time Recording Server
        self._init_fastapi_server()

        self._init_ui()
        self._load_profiles()

    def _init_fastapi_server(self) -> None:
        """Initialize and start FastAPI WebSocket server for real-time recording."""
        try:
            from automation.fastapi_integration import start_fastapi_in_daemon
            
            # Start FastAPI server in daemon thread (auto-stops when app closes)
            start_fastapi_in_daemon(host="127.0.0.1", port=8000)
            
            print("✅ FastAPI Real-time Recording Server started on ws://127.0.0.1:8000/ws")
        except Exception as e:
            print(f"⚠️ Failed to start FastAPI server: {e}")
            print("   Real-time recording features will be unavailable.")

    def _init_ui(self) -> None:
        self.title_font = QFont("Segoe UI", 14, QFont.Weight.Bold)
        self.body_font = QFont("Segoe UI", 10)
        self.mono_font = QFont("Consolas", 9)

        self.setStyleSheet(
            f"""
            /* ===== DISABLE ALL FOCUS OUTLINES (Dashed Borders) ===== */
            * {{
                outline: none;
            }}
            QWidget:focus {{
                outline: none;
            }}
            
            /* ===== Main Window ===== */
            QMainWindow {{ 
                background: {BG_DARK}; 
                color: {TEXT_PRIMARY}; 
            }}
            
            /* ===== Toolbar ===== */
            QToolBar {{ 
                background: {BG_MEDIUM}; 
                padding: 12px 16px; 
                spacing: 8px;
                border-bottom: 1px solid {BORDER};
            }}
            QToolButton {{ 
                color: {TEXT_PRIMARY}; 
                padding: 8px 12px; 
                border-radius: 8px;
                font-weight: 500;
                outline: none;
            }}
            QToolButton:hover {{ 
                background: {CARD_HOVER};
            }}
            QToolButton:pressed {{
                background: {BG_LIGHT};
            }}
            QToolButton:focus {{
                outline: none;
            }}
            
            /* ===== Input Fields ===== */
            QLineEdit {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 2px solid {BORDER};
                border-radius: 12px;
                padding: 10px 16px;
                font-size: 11pt;
                outline: none;
            }}
            QLineEdit:focus {{
                border-color: {PRIMARY};
                background: {BG_MEDIUM};
                outline: none;
            }}
            
            /* ===== Table ===== */
            QTableWidget {{
                background: transparent;
                color: {TEXT_PRIMARY};
                gridline-color: transparent;
                selection-background-color: {PRIMARY};
                selection-color: white;
                border: none;
                alternate-background-color: {BG_MEDIUM};
                outline: none;
            }}
            QTableWidget::item {{ 
                padding: 12px 10px;
                border-bottom: 1px solid {BORDER};
                outline: none;
            }}
            QTableWidget::item:hover {{ 
                background: {CARD_HOVER};
            }}
            QTableWidget::item:selected {{
                background: {PRIMARY};
                color: white;
                outline: none;
            }}
            QTableWidget::item:alternate {{
                background: {BG_MEDIUM};
            }}
            QTableWidget::item:focus {{
                outline: none;
            }}
            QHeaderView::section {{
                background: {BG_MEDIUM};
                color: {TEXT_SECONDARY};
                padding: 12px 10px;
                border: none;
                border-bottom: 2px solid {BORDER};
                font-weight: 600;
                font-size: 10pt;
                outline: none;
            }}
            
            /* ===== Text Edit / Details ===== */
            QTextEdit {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 12px;
                padding: 16px;
                font-family: Consolas, Monaco, monospace;
                font-size: 9pt;
                outline: none;
            }}
            QTextEdit:focus {{
                outline: none;
            }}
            
            /* ===== Buttons ===== */
            QPushButton {{
                color: {TEXT_PRIMARY};
                background: {BG_LIGHT};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 10px 20px;
                font-weight: 600;
                font-size: 10pt;
                outline: none;
            }}
            QPushButton:hover {{
                background: {CARD_HOVER};
                border-color: {BORDER_LIGHT};
            }}
            QPushButton:pressed {{
                background: {BORDER};
            }}
            QPushButton:focus {{
                outline: none;
            }}
            
            /* ===== Primary Button ===== */
            QPushButton#primary {{
                background: {GRADIENT_PRIMARY};
                color: white;
                font-weight: 700;
                border: none;
                padding: 12px 24px;
                outline: none;
            }}
            QPushButton#primary:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7C3AED, stop:1 #A855F7);
            }}
            QPushButton#primary:focus {{
                outline: none;
            }}
            
            /* ===== Success Button ===== */
            QPushButton#success {{
                background: {GRADIENT_SUCCESS};
                color: white;
                font-weight: 700;
                border: none;
                outline: none;
            }}
            QPushButton#success:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #059669, stop:1 #16A34A);
            }}
            QPushButton#success:focus {{
                outline: none;
            }}
            
            /* ===== Danger Button ===== */
            QPushButton#danger {{
                background: {GRADIENT_DANGER};
                color: white;
                font-weight: 700;
                border: none;
                outline: none;
            }}
            QPushButton#danger:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #DC2626, stop:1 #F87171);
            }}
            QPushButton#danger:focus {{
                outline: none;
            }}
            
            /* ===== Status Bar ===== */
            QStatusBar {{ 
                background: {BG_MEDIUM}; 
                color: {TEXT_MUTED}; 
                padding: 8px 16px;
                border-top: 1px solid {BORDER};
            }}
            
            /* ===== Scrollbar ===== */
            QScrollBar:vertical {{
                background: {BG_MEDIUM};
                width: 12px;
                border-radius: 6px;
                outline: none;
            }}
            QScrollBar::handle:vertical {{
                background: {BG_LIGHT};
                border-radius: 6px;
                min-height: 20px;
                outline: none;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {CARD_HOVER};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            
            /* ===== Checkbox ===== */
            QCheckBox {{
                color: {TEXT_PRIMARY};
                spacing: 8px;
                outline: none;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {BORDER};
                border-radius: 4px;
                background: {CARD_BG};
                outline: none;
            }}
            QCheckBox::indicator:checked {{
                background: {PRIMARY};
                border-color: {PRIMARY};
            }}
            QCheckBox::indicator:hover {{
                border-color: {PRIMARY};
            }}
            QCheckBox:focus {{
                outline: none;
            }}
            
            /* ===== Splitter ===== */
            QSplitter::handle {{
                background: {BORDER};
                outline: none;
            }}
            QSplitter::handle:hover {{
                background: {BORDER_LIGHT};
            }}
            """
        )

        toolbar = QToolBar("Main")
        toolbar.setIconSize(QSize(22, 22))
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.addToolBar(toolbar)

        self.action_new = QAction("➕ New Profile", self)
        self.action_new.setShortcut(QKeySequence("Ctrl+N"))
        self.action_new.setToolTip("Create a new browser profile with custom settings (Ctrl+N)")
        self.action_new.triggered.connect(self._create_profile)  # type: ignore
        toolbar.addAction(self.action_new)  # type: ignore

        self.action_edit = QAction("✏️ Edit", self)
        self.action_edit.setShortcut(QKeySequence("Ctrl+E"))
        self.action_edit.setToolTip("Edit the selected profile's fingerprint settings (Ctrl+E)")
        self.action_edit.triggered.connect(self._edit_profile)  # type: ignore
        toolbar.addAction(self.action_edit)  # type: ignore

        self.action_delete = QAction("🗑️ Delete", self)
        self.action_delete.setShortcut(QKeySequence("Del"))
        self.action_delete.setToolTip("Permanently delete selected profile(s) (Del)")
        self.action_delete.triggered.connect(self._delete_profile)  # type: ignore
        toolbar.addAction(self.action_delete)  # type: ignore

        toolbar.addSeparator()

        self.action_launch = QAction("🚀 Launch", self)
        self.action_launch.setShortcut(QKeySequence("Ctrl+L"))
        self.action_launch.setToolTip("Launch browser with selected profile's fingerprint (Ctrl+L)")
        self.action_launch.triggered.connect(self._launch_profile)  # type: ignore
        toolbar.addAction(self.action_launch)  # type: ignore

        self.action_restart = QAction("🔄 Restart", self)
        self.action_restart.setShortcut(QKeySequence("Ctrl+R"))
        self.action_restart.setToolTip("Stop and restart the browser instance (Ctrl+R)")
        self.action_restart.triggered.connect(self._restart_profiles)  # type: ignore
        toolbar.addAction(self.action_restart)  # type: ignore

        toolbar.addSeparator()

        self.action_refresh = QAction("🔃 Refresh", self)
        self.action_refresh.setShortcut(QKeySequence("F5"))
        self.action_refresh.setToolTip("Reload the profile list from database (F5)")
        self.action_refresh.triggered.connect(self._load_profiles)  # type: ignore
        toolbar.addAction(self.action_refresh)  # type: ignore

        self.action_pause = QAction("⏸️ Pause", self)
        self.action_pause.setToolTip("Pause or resume the selected profile's activity")
        self.action_pause.triggered.connect(self._toggle_pause_profile)  # type: ignore
        toolbar.addAction(self.action_pause)  # type: ignore

        toolbar.addSeparator()

        # Flow Editor action
        self.action_flow = QAction("🎯 Flow Editor", self)
        self.action_flow.setShortcut(QKeySequence("Ctrl+F"))
        self.action_flow.setToolTip("Open Visual Flow Automation Editor (Ctrl+F)")
        self.action_flow.triggered.connect(self._open_flow_editor)  # type: ignore
        toolbar.addAction(self.action_flow)  # type: ignore

        toolbar.addSeparator()

        # Settings action
        self.action_settings = QAction("⚙️ Settings", self)
        self.action_settings.setShortcut(QKeySequence("Ctrl+,"))
        self.action_settings.setToolTip("Open application settings (Ctrl+,)")
        self.action_settings.triggered.connect(self._open_settings)  # type: ignore
        toolbar.addAction(self.action_settings)  # type: ignore

        # Create main tab widget
        self.main_tabs = QTabWidget(self)
        self.main_tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {BORDER};
                background: {BG_DARK};
                border-radius: 8px;
            }}
            QTabBar::tab {{
                background: {BG_MEDIUM};
                color: {TEXT_SECONDARY};
                padding: 12px 24px;
                margin-right: 4px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }}
            QTabBar::tab:selected {{
                background: {PRIMARY};
                color: white;
            }}
            QTabBar::tab:hover {{
                background: {BG_LIGHT};
                color: {TEXT_PRIMARY};
            }}
        """)

        # Profiles Tab
        profiles_widget = QWidget()
        profiles_layout = QHBoxLayout(profiles_widget)
        profiles_layout.setContentsMargins(0, 0, 0, 0)
        profiles_layout.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal, profiles_widget)
        splitter.setHandleWidth(6)

        left_frame = QFrame(splitter)
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(16, 14, 10, 14)
        left_layout.setSpacing(12)

        header_row = QWidget(left_frame)
        header_layout = QHBoxLayout(header_row)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(10)

        title = QLabel("📁 Browser Profiles")
        title.setFont(self.title_font)
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 16pt;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.search_edit = QLineEdit(left_frame)
        self.search_edit.setPlaceholderText("🔍 Search profiles by name or user agent...")
        self.search_edit.setFixedWidth(480)
        self.search_edit.textChanged.connect(self._filter_profiles)  # type: ignore
        header_layout.addWidget(self.search_edit)

        left_layout.addWidget(header_row)
        
        # Statistics bar
        stats_widget = QWidget(left_frame)
        stats_layout = QHBoxLayout(stats_widget)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(16)
        
        self.total_label = QLabel("📊 Total: 0")
        self.total_label.setStyleSheet(f"color: {TEXT_SECONDARY}; padding: 4px 8px; background: {BG_MEDIUM}; border-radius: 6px;")
        
        self.active_label = QLabel("✅ Active: 0")
        self.active_label.setStyleSheet(f"color: {SUCCESS}; padding: 4px 8px; background: {BG_MEDIUM}; border-radius: 6px;")
        
        self.paused_label = QLabel("⏸️ Paused: 0")
        self.paused_label.setStyleSheet(f"color: {DANGER}; padding: 4px 8px; background: {BG_MEDIUM}; border-radius: 6px;")
        
        stats_layout.addWidget(self.total_label)
        stats_layout.addWidget(self.active_label)
        stats_layout.addWidget(self.paused_label)
        stats_layout.addStretch()
        
        left_layout.addWidget(stats_widget)

        self.table = QTableWidget(self)
        # add Select checkbox column + ID + Name + UA + Proxy + Status
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Select", "ID", "Name", "User Agent", "Proxy", "Status"])  # type: ignore
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        vertical_header = self.table.verticalHeader()
        if vertical_header:
            vertical_header.setVisible(False)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(False)  # Disable to control colors manually
        # Use ExtendedSelection for Ctrl+Click and Shift+Click support
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        header = self.table.horizontalHeader()
        # column 0 = checkbox, 1 = ID, 2 = name, 3 = UA, 4 = proxy, 5 = status
        if header:
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setCursor(Qt.CursorShape.PointingHandCursor)

        # interactions
        self.table.itemSelectionChanged.connect(self._on_selection_changed)  # type: ignore
        self.table.itemDoubleClicked.connect(self._on_double_click)  # type: ignore
        self.table.itemClicked.connect(self._on_item_clicked)  # type: ignore
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._table_context_menu)  # type: ignore

        left_layout.addWidget(self.table, 1)

        # now that self.table exists, connect selection changes and initialize states
        selection_model = self.table.selectionModel()
        if selection_model:
            selection_model.selectionChanged.connect(lambda a, b: self._update_actions_and_buttons())  # type: ignore
        self._update_actions_and_buttons()

        # select-all checkbox in the corner
        self.select_all_cb = QCheckBox(self)
        self.select_all_cb.setToolTip("Select / Deselect all visible profiles")
        self.select_all_cb.stateChanged.connect(self._on_select_all_toggled)  # type: ignore
        self.table.setCornerWidget(self.select_all_cb)
        # update buttons when checkboxes change
        self.table.itemChanged.connect(self._on_table_item_changed)  # type: ignore
        self.table.itemChanged.connect(self._on_table_item_changed)  # type: ignore

        right_frame = QFrame(self)
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(14, 12, 14, 12)
        right_layout.setSpacing(12)

        card_title = QLabel("📋 Profile Details")
        card_title.setFont(self.title_font)
        card_title.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 14pt;")
        # add an "Edit details" button next to the title so user can edit current profile directly
        header_widget = QWidget(self)
        header_hlayout = QHBoxLayout(header_widget)
        header_hlayout.setContentsMargins(0, 0, 0, 0)
        header_hlayout.setSpacing(8)
        header_hlayout.addWidget(card_title)
        header_hlayout.addStretch()

        # Edit-details button opens the same ProfileDialog used for editing
        self.btn_edit_details = QPushButton("✏️ Edit Details", self)
        self.btn_edit_details.setFixedHeight(40)
        self.btn_edit_details.setToolTip("Edit the selected profile's details")
        self.btn_edit_details.clicked.connect(self._edit_profile)  # type: ignore
        header_hlayout.addWidget(self.btn_edit_details)

        right_layout.addWidget(header_widget)

        self.details = QTextEdit(self)
        self.details.setReadOnly(True)
        self.details.setFont(self.mono_font)
        self.details.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        right_layout.addWidget(self.details, 1)

        # Quick info panel
        info_panel = QWidget(self)
        info_layout = QHBoxLayout(info_panel)
        info_layout.setContentsMargins(0, 8, 0, 8)
        info_layout.setSpacing(12)
        
        tip_label = QLabel("💡 TIP: Double-click to launch | Right-click for menu")
        tip_label.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 9pt; font-style: italic;")
        info_layout.addWidget(tip_label)
        info_layout.addStretch()
        
        right_layout.addWidget(info_panel)

        # action buttons container (use QWidget to host the QHBoxLayout)
        actions_widget = QWidget(self)
        actions_layout = QHBoxLayout(actions_widget)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(10)

        self.btn_launch = QPushButton("🚀 Launch Browser", self)
        self.btn_launch.setObjectName("primary")
        self.btn_launch.clicked.connect(self._launch_profile)  # type: ignore
        self.btn_launch.setFixedHeight(44)
        self.btn_launch.setToolTip("Launch the selected browser profile")
        actions_layout.addWidget(self.btn_launch)

        self.btn_edit = QPushButton("✏️ Edit", self)
        self.btn_edit.clicked.connect(self._edit_profile)  # type: ignore
        self.btn_edit.setFixedHeight(40)
        self.btn_edit.setToolTip("Edit profile settings")
        actions_layout.addWidget(self.btn_edit)

        self.btn_attach_proxy = QPushButton("🔗 Attach Proxy", self)
        self.btn_attach_proxy.setObjectName("success")
        self.btn_attach_proxy.clicked.connect(self._attach_proxy_to_profiles)  # type: ignore
        self.btn_attach_proxy.setFixedHeight(40)
        self.btn_attach_proxy.setToolTip("Attach a proxy to selected profile(s)")
        actions_layout.addWidget(self.btn_attach_proxy)

        self.btn_delete = QPushButton("🗑️ Delete", self)
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self._delete_profile)  # type: ignore
        self.btn_delete.setFixedHeight(40)
        self.btn_delete.setToolTip("Delete selected profile(s)")
        actions_layout.addWidget(self.btn_delete)

        self.btn_pause = QPushButton("⏸️ Pause", self)
        self.btn_pause.clicked.connect(self._toggle_pause_profile)  # type: ignore
        self.btn_pause.setFixedHeight(40)
        self.btn_pause.setToolTip("Pause or resume profile")
        actions_layout.addWidget(self.btn_pause)

        self.btn_restart = QPushButton("🔄 Restart", self)
        self.btn_restart.setObjectName("success")
        self.btn_restart.clicked.connect(self._restart_profiles)  # type: ignore
        self.btn_restart.setFixedHeight(40)
        self.btn_restart.setToolTip("Restart browser instance")
        actions_layout.addWidget(self.btn_restart)

        

        right_layout.addWidget(actions_widget)
        buttons = [
            self.btn_launch,
            self.btn_edit,
            self.btn_attach_proxy,
            self.btn_delete,
            self.btn_pause,
            self.btn_restart
        ]

        for btn in buttons:
            btn.setStyleSheet(f"""
                QPushButton {{
                    padding-left: 5px;       /* lùi text 5px */
                }}
            """)

        splitter.addWidget(left_frame)
        splitter.addWidget(right_frame)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)

        profiles_layout.addWidget(splitter)
        
        # Create Enterprise Dashboard
        self.dashboard = EnterpriseDashboard(main_window=self)
        
        # Add tabs (Dashboard first!)
        self.main_tabs.addTab(self.dashboard, "🏠 Dashboard")
        self.main_tabs.addTab(profiles_widget, "📁 Browser Profiles")
        
        # Create and add Proxy Management tab
        self.proxy_panel = ProxyPanel(self.db, self)
        self.main_tabs.addTab(self.proxy_panel, "🌐 Proxy Management")
        
        # Create and add Unified Recorder tab (Browser + System Monitor)
        self.recorder_panel = UnifiedRecorderPanel(self)
        self.recorder_panel.recording_started.connect(self._on_recording_started)
        self.recorder_panel.recording_stopped.connect(self._on_recording_stopped)
        self.recorder_panel.recording_saved.connect(self._on_recording_saved)
        self.main_tabs.addTab(self.recorder_panel, "🎬 Activity Recorder")
        

        # Create and add Unified Flow Editor tab (combines Visual and Text builders)
        self.unified_flow_editor = UnifiedFlowEditor(self)
        self.unified_flow_editor.flow_saved.connect(self._on_flow_saved)
        self.unified_flow_editor.workflow_saved.connect(self._on_workflow_saved)
        self.main_tabs.addTab(self.unified_flow_editor, "🔧 Flow Editor")

        
        # 🆕 Connect Recorder Panel to Flow Editor for real-time updates
        self.recorder_panel.flow_editor = self.unified_flow_editor  # type: ignore
        print("✅ Recorder Panel connected to Flow Editor")
        
        # RPA Integration disabled for UnifiedRecorderPanel
        # (Real-time flow generation not available in unified mode)
        self.rpa_integration = None
        
        # Connect tab change to update dashboard stats
        self.main_tabs.currentChanged.connect(self._on_tab_changed)  # type: ignore
        
        self.setCentralWidget(self.main_tabs)

        # status bar
        self.status = QStatusBar(self)
        self.setStatusBar(self.status)
        self.status.showMessage("Ready")

        # now that all UI elements exist, connect selection changes and initialize states
        self._update_actions_and_buttons()

    def _load_profiles(self) -> None:
        """Load and display profiles from the database."""
        self._all_profiles = self.db.get_profiles()
        self._displayed_profiles = list(self._all_profiles)
        self._apply_profiles_to_table(self._displayed_profiles)
        self._update_status()
        self._update_statistics()
    
    def _update_statistics(self) -> None:
        """Update the statistics labels."""
        total = len(self._all_profiles)
        active = 0
        paused = 0
        
        for profile in self._all_profiles:
            if hasattr(profile, "paused"):
                if bool(getattr(profile, "paused")):
                    paused += 1
                else:
                    active += 1
            elif hasattr(profile, "active"):
                if bool(getattr(profile, "active")):
                    active += 1
                else:
                    paused += 1
            else:
                active += 1  # Default to active if no status info
        
        self.total_label.setText(f"📊 Total: {total}")
        self.active_label.setText(f"✅ Active: {active}")
        self.paused_label.setText(f"⏸️ Paused: {paused}")

    def _apply_profiles_to_table(self, profiles: List[Profile]) -> None:
        # block signals while populating to avoid spurious itemChanged handling
        self.table.blockSignals(True)
        self.table.setRowCount(len(profiles))
        
        # Import for colors
        from PyQt6.QtGui import QColor, QBrush
        
        for row_idx, profile in enumerate(profiles):
            # checkbox item (select)
            cb_item = QTableWidgetItem()
            cb_item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            cb_item.setCheckState(Qt.CheckState.Unchecked)

            # Use row index + 1 as STT (sequential number) instead of database ID
            id_item = QTableWidgetItem(str(row_idx + 1))
            id_item.setFlags(id_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            id_item.setForeground(QColor(TEXT_PRIMARY))  # Ensure text color
            # Store real database ID in UserRole for internal operations
            id_item.setData(Qt.ItemDataRole.UserRole, profile.id)

            name_item = QTableWidgetItem(profile.name or "")
            name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            name_item.setForeground(QColor(TEXT_PRIMARY))  # Ensure text color

            ua_item = QTableWidgetItem(profile.user_agent or "")
            ua_item.setFlags(ua_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            ua_item.setForeground(QColor(TEXT_PRIMARY))  # Ensure text color

            # Get proxy information
            proxy_text = "🚫 No Proxy"
            if profile.proxy_id:
                try:
                    proxy = self.db.get_proxy(profile.proxy_id)
                    if proxy:
                        proxy_text = f"🌐 {proxy['name']}"
                except:
                    proxy_text = "⚠️ Invalid Proxy"
            elif profile.proxy:
                # Fallback to manual proxy string
                proxy_text = f"📝 {profile.proxy[:30]}..."
            
            proxy_item = QTableWidgetItem(proxy_text)
            proxy_item.setFlags(proxy_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            proxy_item.setForeground(QColor(TEXT_PRIMARY))  # Ensure text color

            # determine paused/active state (robust to different DB schemas)
            paused = False
            if hasattr(profile, "paused"):
                paused = bool(getattr(profile, "paused"))
            elif hasattr(profile, "active"):
                paused = not bool(getattr(profile, "active"))

            status_text = "⏸️ Paused" if paused else "✅ Active"
            status_item = QTableWidgetItem(status_text)
            status_item.setFlags(status_item.flags() & ~Qt.ItemFlag.ItemIsEditable)

            # color status with modern colors
            from PyQt6.QtGui import QColor
            status_item.setForeground(QColor(DANGER) if paused else QColor(SUCCESS))
            # make it bold
            from PyQt6.QtGui import QFont
            status_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
            status_item.setFont(status_font)

            # alignment
            id_item.setData(Qt.ItemDataRole.TextAlignmentRole,
                            int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft))
            name_item.setData(Qt.ItemDataRole.TextAlignmentRole,
                              int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft))
            ua_item.setData(Qt.ItemDataRole.TextAlignmentRole,
                            int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft))
            proxy_item.setData(Qt.ItemDataRole.TextAlignmentRole,
                               int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft))
            status_item.setData(Qt.ItemDataRole.TextAlignmentRole,
                                int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft))
            
            # Set default white background for all items (no alternating)
            white_brush = QBrush(Qt.GlobalColor.white)
            
            cb_item.setBackground(white_brush)
            id_item.setBackground(white_brush)
            name_item.setBackground(white_brush)
            ua_item.setBackground(white_brush)
            proxy_item.setBackground(white_brush)
            status_item.setBackground(white_brush)

            # column order: 0=checkbox, 1=id, 2=name, 3=ua, 4=proxy, 5=status
            self.table.setItem(row_idx, 0, cb_item)
            self.table.setItem(row_idx, 1, id_item)
            self.table.setItem(row_idx, 2, name_item)
            self.table.setItem(row_idx, 3, ua_item)
            self.table.setItem(row_idx, 4, proxy_item)
            self.table.setItem(row_idx, 5, status_item)
        self.table.resizeRowsToContents()
        # reset select-all checkbox state
        try:
            self.select_all_cb.setTristate(False)
            self.select_all_cb.setCheckState(Qt.CheckState.Unchecked)
        except Exception:
            pass
        self.table.blockSignals(False)
        # update actions/buttons according to checked rows
        self._update_actions_and_buttons()

    def _update_status(self, message: Optional[str] = None) -> None:
        total = len(self._all_profiles)
        shown = len(self._displayed_profiles)
        if message:
            self.status.showMessage(f"📌 {message}", 4000)
        else:
            self.status.showMessage(f"📊 Profiles: {shown} of {total} displayed | 🔐 Antidetect Browser Manager")

    def _filter_profiles(self, text: str) -> None:
        q = (text or "").strip().lower()
        if not q:
            self._displayed_profiles = list(self._all_profiles)
        else:
            self._displayed_profiles = [
                p for p in self._all_profiles
                if q in (p.name or "").lower() or q in (p.user_agent or "").lower()
            ]
        self._apply_profiles_to_table(self._displayed_profiles)
        self._update_status()

    def _get_selected_profile(self) -> Optional[Profile]:
        selection_model = self.table.selectionModel()
        if not selection_model:
            return None
        selected = selection_model.selectedRows()
        if not selected:
            return None
        row_index = selected[0].row()
        # ID is in column 1 (column 0 is the checkbox)
        id_item = self.table.item(row_index, 1)
        if not id_item:
            return None
        try:
            # Get the real database ID from UserRole (not the display STT)
            pid = id_item.data(Qt.ItemDataRole.UserRole)
            if pid is None:
                pid = int(id_item.text())
        except (ValueError, TypeError):
            return None
        return self.db.get_profile(pid)

    def _get_selected_profiles(self) -> List[Profile]:
        """Return list of selected Profile objects (may be empty).
        Prefers checked rows (checkbox column). If none checked, falls back to row selection."""
        # prefer checked rows (column 0). If none checked, fallback to selected rows.
        checked_rows: List[int] = []
        for r in range(self.table.rowCount()):
            it = self.table.item(r, 0)
            if it and it.checkState() == Qt.CheckState.Checked:
                checked_rows.append(r)
        print(f"🔍 Checked rows: {checked_rows}")  # Debug log
        if checked_rows:
            rows = checked_rows
        else:
            selection_model = self.table.selectionModel()
            if selection_model:
                rows = [idx.row() for idx in selection_model.selectedRows()]
            else:
                rows = []
            print(f"🔍 Selected rows (fallback): {rows}")  # Debug log
        profiles: List[Profile] = []
        for r in rows:
            id_item = self.table.item(r, 1)  # id now in column 1
            if not id_item:
                continue
            try:
                # Get the real database ID from UserRole (not the display STT)
                pid = id_item.data(Qt.ItemDataRole.UserRole)
                if pid is None:
                    # Fallback to text (old behavior)
                    pid = int(id_item.text())
                print(f"🔍 Getting profile with ID: {pid}")  # Debug log
            except (ValueError, TypeError) as e:
                print(f"⚠️ Error parsing ID: {e}")  # Debug log
                continue
            p = self.db.get_profile(pid)
            if p:
                print(f"✅ Found profile: {p.name} (ID: {p.id})")  # Debug log
                profiles.append(p)
            else:
                print(f"⚠️ Profile with ID {pid} not found in database")  # Debug log
        return profiles

    def _on_selection_changed(self) -> None:
        profile = self._get_selected_profile()
        if profile:
            self._show_profile_details(profile)
        else:
            self._show_welcome_message()
        self._update_actions_and_buttons()
    
    def _show_welcome_message(self) -> None:
        """Display a welcome message when no profile is selected."""
        welcome_text = (
            "╔═══════════════════════════════════════════════╗\n"
            "║  🔐 ANTIDETECT BROWSER MANAGER                ║\n"
            "╚═══════════════════════════════════════════════╝\n\n"
            "👋 Welcome! Select a profile to view details.\n\n"
            "✨ QUICK START:\n"
            "  • Click '➕ New Profile' to create your first profile\n"
            "  • Select a profile from the table to see details\n"
            "  • Double-click a profile to launch browser\n"
            "  • Right-click for more options\n\n"
            "⌨️ KEYBOARD SHORTCUTS:\n"
            "  • Ctrl+N  → Create new profile\n"
            "  • Ctrl+E  → Edit selected profile\n"
            "  • Ctrl+L  → Launch browser\n"
            "  • Ctrl+R  → Restart browser\n"
            "  • F5      → Refresh profile list\n"
            "  • Del     → Delete selected profile\n\n"
            "🎯 FEATURES:\n"
            "  • Custom fingerprinting for each profile\n"
            "  • Proxy support for anonymous browsing\n"
            "  • Canvas & audio fingerprint protection\n"
            "  • WebGL vendor/renderer spoofing\n"
            "  • Timezone & geolocation override\n"
            "  • Multi-profile management\n\n"
            "💡 TIP: Use the search bar to quickly find profiles\n"
            "     by name or user agent!\n"
        )
        self.details.setPlainText(welcome_text)
        self.details.setStyleSheet(f"""
            QTextEdit {{
                background: {CARD_BG};
                color: {TEXT_SECONDARY};
                border: 1px solid {BORDER};
                border-radius: 12px;
                padding: 16px;
                font-family: Consolas, Monaco, monospace;
                font-size: 9pt;
                line-height: 1.5;
            }}
        """)

    def _show_profile_details(self, profile: Profile) -> None:
        # Modern formatted profile details with emojis
        paused = False
        if hasattr(profile, "paused"):
            paused = bool(getattr(profile, "paused"))
        elif hasattr(profile, "active"):
            paused = not bool(getattr(profile, "active"))
        
        status_emoji = "⏸️ Paused" if paused else "✅ Active"
        
        txt = (
            f"╔═══════════════════════════════════════════════╗\n"
            f"║  PROFILE INFORMATION                          ║\n"
            f"╚═══════════════════════════════════════════════╝\n\n"
            f"🆔 ID: {profile.id}\n"
            f"📝 Name: {profile.name}\n"
            f"📊 Status: {status_emoji}\n\n"
            f"╔═══════════════════════════════════════════════╗\n"
            f"║  BROWSER CONFIGURATION                        ║\n"
            f"╚═══════════════════════════════════════════════╝\n\n"
            f"🌐 User Agent:\n   {profile.user_agent}\n\n"
            f"🌍 Browser: {getattr(profile, 'browser', 'Chrome (default)')}\n"
            f"🔒 Proxy: {getattr(profile, 'proxy', 'None')}\n\n"
            f"╔═══════════════════════════════════════════════╗\n"
            f"║  METADATA (JSON)                              ║\n"
            f"╚═══════════════════════════════════════════════╝\n\n"
            f"{getattr(profile, 'meta', 'No metadata available')}"
        )
        self.details.setPlainText(txt)
        self._update_status(f"✨ Selected: {profile.name} (ID: {profile.id})")

    def _on_item_clicked(self, item: QTableWidgetItem) -> None:
        """Handle single click on table items with toggle behavior."""
        row = item.row()
        
        if item.column() == 0:  # Checkbox column
            # Block signals temporarily to prevent selection change
            self.table.blockSignals(True)
            
            # Toggle checkbox state
            current_state = item.checkState()
            if current_state == Qt.CheckState.Checked:
                item.setCheckState(Qt.CheckState.Unchecked)
            else:
                item.setCheckState(Qt.CheckState.Checked)
            
            # Unblock signals
            self.table.blockSignals(False)
            
            # Update select-all state and buttons
            self._on_table_item_changed(item)
        else:
            # For other columns: toggle row selection
            # Check if this row is currently selected
            checkbox_item = self.table.item(row, 0)
            if not checkbox_item:
                return
            is_selected = checkbox_item.checkState() == Qt.CheckState.Checked
            
            # Block signals to prevent multiple updates
            self.table.blockSignals(True)
            
            # Toggle the checkbox for this row
            checkbox_item = self.table.item(row, 0)
            if checkbox_item:
                if is_selected:
                    checkbox_item.setCheckState(Qt.CheckState.Unchecked)
                else:
                    checkbox_item.setCheckState(Qt.CheckState.Checked)
            
            # Unblock signals
            self.table.blockSignals(False)
            
            # Update select-all state and buttons
            if checkbox_item:
                self._on_table_item_changed(checkbox_item)

    def _on_double_click(self, item: QTableWidgetItem) -> None:
        """Handle double click - launch profile."""
        if item.column() != 0:  # Don't launch on checkbox double-click
            self._launch_profile()

    def _table_context_menu(self, pos: QPoint) -> None:
        idx = self.table.indexAt(pos)
        if not idx.isValid():
            return
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 8px;
            }}
            QMenu::item {{
                padding: 8px 24px 8px 12px;
                border-radius: 6px;
            }}
            QMenu::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
        """)
        menu.addAction("🚀 Launch Browser", self._launch_profile)  # type: ignore
        menu.addAction("✏️ Edit Profile", self._edit_profile)  # type: ignore
        menu.addAction("⏸️ Pause/Resume", self._toggle_pause_profile)  # type: ignore
        menu.addSeparator()
        menu.addAction("🗑️ Delete Profile", self._delete_profile)  # type: ignore
        viewport = self.table.viewport()
        if viewport:
            menu.exec(viewport.mapToGlobal(pos))  # type: ignore

    def _create_profile(self) -> None:
        dlg = ProfileDialog(self.db, parent=self)
        result = dlg.exec()
        if result == QDialog.DialogCode.Accepted:
            self._load_profiles()
            self._update_status("✨ Profile created successfully!")

    def _edit_profile(self) -> None:
        profile = self._get_selected_profile()
        if not profile:
            msg = QMessageBox(self)
            msg.setWindowTitle("Select Profile")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText("Please select a profile to edit.")
            style_message_box(msg, "info")
            msg.exec()
            return
        dlg = ProfileDialog(self.db, profile=profile, parent=self)
        result = dlg.exec()
        if result == QDialog.DialogCode.Accepted:
            self._load_profiles()
            self._update_status("✅ Profile updated successfully!")
            self._update_status("Profile updated")

    def _delete_profile(self) -> None:
        profiles = self._get_selected_profiles()
        if not profiles:
            msg = QMessageBox(self)
            msg.setWindowTitle("Select Profile")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText("Please select one or more profiles to delete.")
            style_message_box(msg, "info")
            msg.exec()
            return

        names = "\n".join(f"- {p.name} (ID {p.id})" for p in profiles)
        confirm_text = (
            f"Are you sure you want to permanently delete {len(profiles)} profile(s)? "
            "This action cannot be undone and will delete all related data:\n\n"
            f"{names}\n\n"
            "Click 'Yes' to confirm or 'No' to cancel."
        )

        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Confirm Deletion")
        box.setText(confirm_text)
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        style_message_box(box, "warning")
        reply = box.exec()
        if reply != QMessageBox.StandardButton.Yes:
            return

        deleted = 0
        failed: List[str] = []
        for profile in profiles:
            try:
                self.db.delete_profile(profile.id)
                deleted += 1
            except Exception as exc:
                print(f"Delete error: {exc}")
                failed.append(f"{profile.name} (ID {profile.id}): {exc}")

        self._load_profiles()
        if failed:
            error_msg = QMessageBox(self)
            error_msg.setWindowTitle("Partial Deletion")
            error_msg.setIcon(QMessageBox.Icon.Warning)
            error_msg.setText(f"Deleted {deleted} profile(s), but encountered errors:")
            error_msg.setDetailedText("\n".join(failed))
            style_message_box(error_msg, "warning")
            error_msg.exec()
            self._update_status(f"❌ Deletion completed with {len(failed)} error(s)")
        else:
            success_msg = QMessageBox(self)
            success_msg.setWindowTitle("Deletion Complete")
            success_msg.setIcon(QMessageBox.Icon.Information)
            success_msg.setText(f"Successfully deleted {deleted} profile(s).")
            style_message_box(success_msg, "success")
            success_msg.exec()
            self._update_status(f"✅ Deleted {deleted} profile(s)")

    def _attach_proxy_to_profiles(self) -> None:
        """Attach a proxy to selected profiles."""
        profiles = self._get_selected_profiles()
        if not profiles:
            msg = QMessageBox(self)
            msg.setWindowTitle("Select Profile")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText("Please select one or more profiles to attach a proxy.")
            style_message_box(msg, "info")
            msg.exec()
            return

        # Create a dialog to select proxy
        
        dialog = QDialog(self)
        dialog.setWindowTitle("🔗 Attach Proxy to Profiles")
        dialog.setMinimumWidth(500)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: {BG_DARK};
            }}
            QLabel {{
                color: {TEXT_PRIMARY};
                font-size: 13px;
            }}
            QComboBox {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 10px 15px;
                font-size: 13px;
                min-height: 40px;
            }}
            QComboBox:focus {{
                border: 2px solid {PRIMARY};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 35px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 7px solid {TEXT_PRIMARY};
                margin-right: 12px;
            }}
            QComboBox QAbstractItemView {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                selection-background-color: {PRIMARY};
                border: 1px solid {BORDER};
                outline: none;
                padding: 5px;
            }}
            QPushButton {{
                background: {BG_MEDIUM};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 10px 25px;
                font-size: 13px;
                font-weight: 600;
                min-height: 40px;
            }}
            QPushButton:hover {{
                background: {BORDER};
                border-color: {PRIMARY};
            }}
            QPushButton#primary {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {PRIMARY}, stop:1 #8B5CF6);
                color: white;
                border: none;
            }}
            QPushButton#primary:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 #8B5CF6, stop:1 {PRIMARY});
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title_label = QLabel(f"Select proxy to attach to {len(profiles)} profile(s):")
        title_label.setStyleSheet(f"font-size: 15px; font-weight: 600; color: {TEXT_PRIMARY}; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Profile names
        profile_names = ", ".join([p.name for p in profiles[:3]])
        if len(profiles) > 3:
            profile_names += f" and {len(profiles) - 3} more..."
        info_label = QLabel(f"📁 {profile_names}")
        info_label.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 12px; margin-bottom: 15px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # Proxy combo box
        proxy_label = QLabel("Choose Proxy:")
        proxy_label.setStyleSheet(f"font-weight: 600; margin-top: 10px;")
        layout.addWidget(proxy_label)
        
        proxy_combo = QComboBox(dialog)
        
        # Populate proxy combo box
        proxy_combo.addItem("🚫 No Proxy (Remove)", None)
        proxies = self.db.get_proxies()
        for proxy in proxies:
            proxy_display = f"🌐 {proxy['name']} ({proxy['host']}:{proxy['port']}) - {proxy['proxy_type'].upper()}"
            if not proxy.get('is_active', 1):
                proxy_display = f"⏸️ {proxy['name']} (Inactive)"
            proxy_combo.addItem(proxy_display, proxy['id'])
        
        layout.addWidget(proxy_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.addStretch()
        
        cancel_btn = QPushButton("✖️ Cancel")
        cancel_btn.clicked.connect(dialog.reject)  # type: ignore
        cancel_btn.setMinimumWidth(120)
        button_layout.addWidget(cancel_btn)
        
        attach_btn = QPushButton("🔗 Attach Proxy")
        attach_btn.setObjectName("primary")
        attach_btn.clicked.connect(dialog.accept)  # type: ignore
        attach_btn.setMinimumWidth(150)
        button_layout.addWidget(attach_btn)
        
        layout.addLayout(button_layout)
        
        # Show dialog
        if dialog.exec() == QDialog.DialogCode.Accepted:
            selected_proxy_id = proxy_combo.currentData()
            
            # Update all selected profiles
            updated = 0
            failed: List[str] = []
            for profile in profiles:
                try:
                    self.db.update_profile(profile.id, {"proxy_id": selected_proxy_id})
                    updated += 1
                except Exception as exc:
                    failed.append(f"{profile.name}: {exc}")
            
            # Reload profiles
            self._load_profiles()
            
            # Show result
            if failed:
                error_msg = QMessageBox(self)
                error_msg.setWindowTitle("Partial Update")
                error_msg.setIcon(QMessageBox.Icon.Warning)
                error_msg.setText(f"Updated {updated} profile(s), but encountered errors:")
                error_msg.setDetailedText("\n".join(failed))
                style_message_box(error_msg, "warning")
                error_msg.exec()
                self._update_status(f"⚠️ Updated {updated} profile(s) with {len(failed)} error(s)")
            else:
                if selected_proxy_id:
                    proxy = self.db.get_proxy(selected_proxy_id)
                    proxy_name = proxy['name'] if proxy else "proxy"
                    msg_text = f"Successfully attached '{proxy_name}' to {updated} profile(s)."
                else:
                    msg_text = f"Successfully removed proxy from {updated} profile(s)."
                
                success_msg = QMessageBox(self)
                success_msg.setWindowTitle("Proxy Attached")
                success_msg.setIcon(QMessageBox.Icon.Information)
                success_msg.setText(msg_text)
                style_message_box(success_msg, "success")
                success_msg.exec()
                self._update_status(f"✅ Proxy attached to {updated} profile(s)")

    def _launch_profile(self) -> None:
        print("🚀 Launch button clicked!")  # Debug log
        profiles = self._get_selected_profiles()
        print(f"📋 Selected profiles count: {len(profiles)}")  # Debug log
        if not profiles:
            print("⚠️ No profiles selected")  # Debug log
            msg = QMessageBox(self)
            msg.setWindowTitle("Select Profile")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText("Please select one or more profiles to launch.")
            style_message_box(msg, "info")
            msg.exec()
            return
        print(f"✅ Launching {len(profiles)} profile(s)...")  # Debug log
        
        # Check if any profile has proxy configured and ask user
        profiles_with_proxy: List[Profile] = []
        for profile in profiles:
            has_proxy = False
            if hasattr(profile, 'proxy_id') and profile.proxy_id:
                has_proxy = True
            elif hasattr(profile, 'proxy') and profile.proxy:
                has_proxy = True
            if has_proxy:
                profiles_with_proxy.append(profile)
        
        # If profiles have proxy, ask user if they want to use it
        use_proxy = True
        # DISABLED: Auto-use proxy without confirmation dialog
        # if profiles_with_proxy:
        #     proxy_names = "\n".join([f"- {p.name}" for p in profiles_with_proxy])
        #     confirm_box = QMessageBox(self)
        #     confirm_box.setIcon(QMessageBox.Icon.Question)
        #     confirm_box.setWindowTitle("Proxy Configuration")
        #     confirm_box.setText(
        #         f"⚠️ {len(profiles_with_proxy)} profile(s) have proxy configured:\n\n{proxy_names}\n\n"
        #         "Do you want to use the proxy? If the proxy is not working, you may get ERR_NO_SUPPORTED_PROXIES error.\n\n"
        #         "Click 'Yes' to use proxy (recommended if proxy is working)\n"
        #         "Click 'No' to launch WITHOUT proxy (direct connection)"
        #     )
        #     confirm_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel)
        #     confirm_box.setDefaultButton(QMessageBox.StandardButton.Yes)
        #     style_message_box(confirm_box, "warning")
        #     reply = confirm_box.exec()
        #     
        #     if reply == QMessageBox.StandardButton.Cancel:
        #         return
        #     elif reply == QMessageBox.StandardButton.No:
        #         use_proxy = False
        
        launched = 0
        errors: List[str] = []
        for profile in profiles:
            original_proxy_id: Optional[int] = None
            original_proxy: Optional[str] = None
            try:
                # Temporarily disable proxy if user chose not to use it
                if not use_proxy:
                    if hasattr(profile, 'proxy_id'):
                        original_proxy_id = profile.proxy_id
                        profile.proxy_id = None  # type: ignore
                    if hasattr(profile, 'proxy'):
                        original_proxy = profile.proxy
                        profile.proxy = ""  # Set to empty string instead of None
                
                _driver = self.browser_manager.launch_profile(profile)
                launched += 1
                
                # Store the driver for playback
                self.active_drivers[profile.id] = _driver
                
                self._update_status(f"✅ Launched profile: {profile.name}")
                
                # Restore original proxy values
                if original_proxy_id is not None:
                    profile.proxy_id = original_proxy_id  # type: ignore
                if original_proxy is not None:
                    profile.proxy = original_proxy
                    
            except Exception as exc:
                import traceback
                error_detail = f"{profile.name}: {str(exc)}\n{traceback.format_exc()}"
                errors.append(error_detail)
                print(f"Launch error for {profile.name}:")
                print(error_detail)
                
                # Restore original proxy values on error too
                if not use_proxy:
                    if original_proxy_id is not None:
                        profile.proxy_id = original_proxy_id  # type: ignore
                    if original_proxy is not None:
                        profile.proxy = original_proxy
        
        # Show result
        if errors:
            error_msg = QMessageBox(self)
            error_msg.setWindowTitle("Launch Errors")
            error_msg.setIcon(QMessageBox.Icon.Warning)
            error_msg.setText(f"Launched {launched} profile(s) successfully.\n\nFailed to launch {len(errors)} profile(s).")
            error_msg.setDetailedText("\n\n".join(errors))
            style_message_box(error_msg, "warning")
            error_msg.exec()
            self._update_status(f"⚠️ Launched {launched}/{len(profiles)} profile(s)")
        else:
            success_msg = QMessageBox(self)
            success_msg.setWindowTitle("Launch Success")
            success_msg.setIcon(QMessageBox.Icon.Information)
            success_msg.setText(f"Successfully launched {launched} profile(s).")
            style_message_box(success_msg, "success")
            success_msg.exec()
            self._update_status(f"✅ Launched {launched} profile(s)")

    def _restart_profiles(self) -> None:
        """Stop then start all selected profiles. Uses BrowserManager API if available."""
        profiles = self._get_selected_profiles()
        if not profiles:
            QMessageBox.information(self, "Select Profile", "Please select one or more profiles to restart.")
            return
        restarted = 0
        errors: List[str] = []
        for profile in profiles:
            try:
                # prefer an atomic restart API
                if hasattr(self.browser_manager, "restart_profile"):
                    self.browser_manager.restart_profile(profile)  # type: ignore
                else:
                    # attempt to stop (many managers provide stop/close); ignore if not available
                    if hasattr(self.browser_manager, "stop_profile"):
                        try:
                            self.browser_manager.stop_profile(profile)  # type: ignore
                        except Exception:
                            pass
                    else:
                        # try wrapper to close browser process if any
                        try:
                            from browser.profile_manager import BrowserProfileWrapper
                            try:
                                wrapper = BrowserProfileWrapper(profile)
                                if hasattr(wrapper, 'close'):
                                    wrapper.close()  # type: ignore
                            except Exception:
                                pass
                        except Exception:
                            pass
                    # then launch
                    self.browser_manager.launch_profile(profile)
                restarted += 1
            except Exception as exc:
                errors.append(f"{profile.name}: {exc}")

        msg = f"Restarted {restarted} profile(s)."
        if errors:
            msg += " Errors: " + "; ".join(errors[:3])
        self._update_status(msg)
        QMessageBox.information(self, "Restart result", msg)
        # refresh UI in case states changed
        self._load_profiles()

    def _open_flow_editor(self) -> None:
        """Open the Visual Flow Automation Editor"""
        from gui.flow_editor import FlowEditorWindow
        
        # Create flow editor window
        self.flow_editor = FlowEditorWindow(self)
        self.flow_editor.show()
        
        self._update_status("Flow Editor opened")
        self.status.showMessage("🎯 Flow Automation Editor opened", 3000)

    def _toggle_pause_profile(self) -> None:
        """Toggle paused state for the selected profile and persist if DB API supports it."""
        profile = self._get_selected_profile()
        if not profile:
            QMessageBox.information(self, "Select Profile", "Please select a profile to pause/resume.")
            return

        # determine current paused state
        paused = False
        if hasattr(profile, "paused"):
            paused = bool(getattr(profile, "paused"))
        elif hasattr(profile, "active"):
            paused = not bool(getattr(profile, "active"))

        new_paused = not paused

        updated = False
        err = None
        try:
            # preferred API: set_profile_paused(id, bool)
            if hasattr(self.db, "set_profile_paused"):
                self.db.set_profile_paused(profile.id, new_paused)  # type: ignore
                updated = True
            # alternate API: set_profile_active(id, bool)
            elif hasattr(self.db, "set_profile_active"):
                self.db.set_profile_active(profile.id, not new_paused)  # type: ignore
                updated = True
            # update_profile(id, **kwargs) or update_profile(id, dict)
            elif hasattr(self.db, "update_profile"):
                try:
                    self.db.update_profile(profile.id, {"paused": new_paused})
                    updated = True
                except Exception:
                    updated = False
            # save_profile(profile) / generic save
            elif hasattr(self.db, "save_profile"):
                setattr(profile, "paused", new_paused)
                try:
                    self.db.save_profile(profile)  # type: ignore
                    updated = True
                except Exception:
                    updated = False
            else:
                # best-effort in-memory change (non-persistent)
                setattr(profile, "paused", new_paused)
                updated = False
        except Exception as exc:
            updated = False
            err = exc

        # Refresh UI and report result
        if updated:
            self._load_profiles()
            self._update_status("Profile paused" if new_paused else "Profile resumed")
            self.status.showMessage(f"{'Paused' if new_paused else 'Resumed'}: {profile.name}", 4000)
        else:
            # if we updated only in-memory, refresh table to reflect change
            try:
                # update in-memory object then refresh table
                setattr(profile, "paused", new_paused)
                self._apply_profiles_to_table(self._displayed_profiles)
                self._update_status("Profile paused (in-memory)" if new_paused else "Profile resumed (in-memory)")
                self.status.showMessage(f"{'Paused' if new_paused else 'Resumed'}: {profile.name}", 4000)
                if err:
                    # show a non-blocking hint in status bar
                    self.status.showMessage(f"Note: could not persist change: {err}", 5000)
            except Exception as exc:
                QMessageBox.critical(self, "Error", f"Could not update profile state: {exc}")

    def _on_select_all_toggled(self, state: int) -> None:
        """Select or deselect all visible rows using the checkbox in the corner."""
        checked = state == Qt.CheckState.Checked
        self.table.blockSignals(True)
        for r in range(self.table.rowCount()):
            it = self.table.item(r, 0)
            if it:
                it.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
        self.table.blockSignals(False)
        self._update_actions_and_buttons()

    def _on_table_item_changed(self, item: QTableWidgetItem) -> None:
        """Handle checkbox changes in the table (column 0). Update select-all, actions, and row highlighting."""
        if item.column() != 0:
            return
        
        # Update row background color and text color based on checkbox state
        row = item.row()
        is_checked = item.checkState() == Qt.CheckState.Checked
        
        # Import QColor for background coloring
        from PyQt6.QtGui import QColor, QBrush
        
        # Set background and text colors for all cells in the row
        if is_checked:
            # Full highlight color when checked (solid primary color)
            bg_brush = QBrush(QColor(PRIMARY))
            text_brush = QBrush(QColor(TEXT_PRIMARY))  # Keep dark text
        else:
            # Default colors when unchecked - pure white background
            bg_brush = QBrush(Qt.GlobalColor.white)
            text_brush = QBrush(QColor(TEXT_PRIMARY))  # Dark text
        
        # Apply to all columns
        for col in range(self.table.columnCount()):
            cell_item = self.table.item(row, col)
            if cell_item:
                cell_item.setBackground(bg_brush)
                # Don't change text color for status column (keep its own color)
                if col != 5:  # Not status column
                    cell_item.setForeground(text_brush)
        
        # Update select-all checkbox state
        total = self.table.rowCount()
        if total == 0:
            try:
                self.select_all_cb.setCheckState(Qt.CheckState.Unchecked)
            except Exception:
                pass
            return
        checked = 0
        for r in range(total):
            row_item: Optional[QTableWidgetItem] = self.table.item(r, 0)
            if row_item and row_item.checkState() == Qt.CheckState.Checked:
                checked += 1
        try:
            if checked == 0:
                self.select_all_cb.setTristate(False)
                self.select_all_cb.setCheckState(Qt.CheckState.Unchecked)
            elif checked == total:
                self.select_all_cb.setTristate(False)
                self.select_all_cb.setCheckState(Qt.CheckState.Checked)
            else:
                self.select_all_cb.setTristate(True)
                self.select_all_cb.setCheckState(Qt.CheckState.PartiallyChecked)
        except Exception:
            pass
        self._update_actions_and_buttons()
    
    def _on_tab_changed(self, index: int) -> None:
        """Handle tab changes and update dashboard when shown"""
        if index == 0:  # Dashboard tab
            self.dashboard.update_stats()

    def _on_recording_started(self, mode: str) -> None:
        """Handle recording started event"""
        if mode == "browser":
            self.automation_recorder.start_recording()
            # Connect recorder to browser manager
            self.browser_manager.recorder = self.automation_recorder  # type: ignore
        self._update_status(f"🔴 Recording {mode} actions...")
        print(f"🔴 {mode.title()} recording started")

    def _on_recording_stopped(self, mode: str, data: dict) -> None:
        """Handle recording stopped event"""
        if mode == "browser":
            _ = self.automation_recorder.stop_recording()  # Stop recording
            # Disconnect recorder from browser manager
            self.browser_manager.recorder = None  # type: ignore
            total = data.get("count", 0)
        else:
            total = data.get("total_actions", 0)
        
        self._update_status(f"⏹️ {mode.title()} recording stopped - {total} actions recorded")
        print(f"⏹️ {mode.title()} recording stopped: {total} actions")

    def _on_recording_saved(self, filepath: str) -> None:
        """Handle recording saved event"""
        self._update_status(f"💾 Recording saved to {filepath}")
        print(f"💾 Recording saved: {filepath}")

    # Playback methods removed - use Flow Editor for playback
    # def _on_playback_started(self, filepath: str) -> None:
    # def _on_playback_stopped(self) -> None:
    
    def _on_workflow_saved(self, filepath: str) -> None:
        """Handle workflow saved event"""
        self._update_status(f"💾 Workflow saved: {filepath}")
        print(f"💾 Workflow saved: {filepath}")
    
    def _on_flow_saved(self, filepath: str) -> None:
        """Handle visual flow saved event"""
        self._update_status(f"🎨 Visual flow saved: {filepath}")
        print(f"🎨 Visual flow saved: {filepath}")

    def _open_settings(self) -> None:
        """Open the application settings dialog."""
        from gui.settings_dialog import SettingsDialog
        dialog = SettingsDialog(self)
        dialog.exec()

    def _update_actions_and_buttons(self) -> None:
        """Enable/disable toolbar actions and bottom buttons based on any checked rows."""
        has_checked = False

        if hasattr(self, "table"):
            for r in range(self.table.rowCount()):
                item = self.table.item(r, 0)
                if item and item.checkState() == Qt.CheckState.Checked:
                    has_checked = True
                    break

        has_selection = has_checked
        if not has_selection and hasattr(self, "table"):
            selection_model = self.table.selectionModel()
            if selection_model:
                has_selection = bool(selection_model.selectedRows())

        # toolbar actions
        for act in ("action_edit", "action_delete", "action_launch", "action_pause"):
            if hasattr(self, act):
                getattr(self, act).setEnabled(has_selection)

        if hasattr(self, "action_restart"):
            self.action_restart.setEnabled(has_selection)

        # buttons
        for btn_name in ("btn_edit", "btn_delete", "btn_launch", "btn_pause", "btn_restart", "btn_attach_proxy"):
            if hasattr(self, btn_name):
                getattr(self, btn_name).setEnabled(has_selection)

        if hasattr(self, "btn_edit_details"):
            self.btn_edit_details.setEnabled(has_selection)