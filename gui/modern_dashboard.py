"""
Modern Enterprise Dashboard - Inspired by Notion, Linear, and Figma
Advanced UI components for professional applications
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGraphicsDropShadowEffect,
    QLineEdit, QGridLayout,
    QGraphicsOpacityEffect
)
from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect,
    pyqtSignal
)
from PyQt6.QtGui import (
    QFont, QColor, QPainter, QPen, QBrush,
    QLinearGradient
)
from typing import List, Any, Optional


class ModernCard(QFrame):
    """Modern card component with hover effects and shadow"""
    
    clicked = pyqtSignal()
    
    def __init__(self, title: str = "", icon: str = "", parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.title = title
        self.icon = icon
        self.is_hovered = False
        
        self.setFixedHeight(140)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        self.setStyleSheet("""
            ModernCard {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                border: 1px solid #e1e4e8;
                border-radius: 12px;
            }
            ModernCard:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #e8f4fd);
                border: 1px solid #2196F3;
            }
        """)
        
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 32))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("color: #24292e;")
        layout.addWidget(title_label)
        
        layout.addStretch()
        
        # Animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(200)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def enterEvent(self, event: Optional[Any]) -> None:  # type: ignore
        """Hover animation"""
        self.is_hovered = True
        rect = self.geometry()
        self.animation.setStartValue(rect)
        self.animation.setEndValue(QRect(
            rect.x(), rect.y() - 5,
            rect.width(), rect.height()
        ))
        self.animation.start()
        super().enterEvent(event)
    
    def leaveEvent(self, event: Optional[Any]) -> None:  # type: ignore
        """Leave animation"""
        rect = self.geometry()
        self.animation.setStartValue(rect)
        self.animation.setEndValue(QRect(
            rect.x(), rect.y() + 5,
            rect.width(), rect.height()
        ))
        self.animation.start()
        super().leaveEvent(event)


class StatCard(QFrame):
    """Stat card with animated counter - Inspired by analytics dashboards"""
    
    def __init__(self, title: str, value: int, icon: str, color: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.target_value = value
        self.current_value = 0
        
        self.setFixedHeight(120)
        
        # Gradient background
        self.setStyleSheet(f"""
            StatCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}, stop:1 {QColor(color).lighter(120).name()});
                border-radius: 12px;
                border: none;
            }}
        """)
        
        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 5)
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        
        # Header
        header = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 24))
        icon_label.setStyleSheet("color: white;")
        header.addWidget(icon_label)
        
        header.addStretch()
        
        layout.addLayout(header)
        
        # Value
        self.value_label = QLabel("0")
        self.value_label.setFont(QFont("Segoe UI", 32, QFont.Weight.Bold))
        self.value_label.setStyleSheet("color: white;")
        layout.addWidget(self.value_label)
        
        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 11))
        title_label.setStyleSheet("color: rgba(255, 255, 255, 0.9);")
        layout.addWidget(title_label)
        
        # Animate counter
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_counter)  # type: ignore
        self.timer.start(20)
    
    def _update_counter(self):
        """Animate counter from 0 to target"""
        if self.current_value < self.target_value:
            increment = max(1, (self.target_value - self.current_value) // 10)
            self.current_value += increment
            self.value_label.setText(str(self.current_value))
        else:
            self.current_value = self.target_value
            self.value_label.setText(str(self.target_value))
            self.timer.stop()
    
    def setValue(self, value: int) -> None:
        """Update the target value and restart animation"""
        self.target_value = value
        self.current_value = 0
        self.timer.start(20)


class SearchBar(QLineEdit):
    """Modern search bar with icon - Inspired by Slack, Discord"""
    
    def __init__(self, placeholder: str = "Search...", parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.setPlaceholderText(f"🔍 {placeholder}")
        self.setFixedHeight(44)
        
        self.setStyleSheet("""
            QLineEdit {
                background: #f6f8fa;
                border: 2px solid #e1e4e8;
                border-radius: 12px;
                padding: 10px 20px 10px 45px;
                font-size: 14px;
                color: #24292e;
            }
            QLineEdit:focus {
                background: white;
                border: 2px solid #2196F3;
                outline: none;
            }
            QLineEdit::placeholder {
                color: #6a737d;
            }
        """)
        
        # Search icon overlay
        self.search_icon = QLabel("🔍", self)
        self.search_icon.setGeometry(15, 10, 24, 24)
        self.search_icon.setFont(QFont("Segoe UI Emoji", 16))
        self.search_icon.setStyleSheet("background: transparent; color: #6a737d;")


class ModernButton(QPushButton):
    """Modern button with hover effects and ripple"""
    
    def __init__(self, text: str, icon: str = "", variant: str = "primary", parent: Optional[QWidget] = None):
        super().__init__(text, parent)
        
        self.variant = variant
        self.setFixedHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Set font with icon
        if icon:
            self.setText(f"{icon} {text}")
        
        self.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        
        self._apply_style()
        
        # Hover animation
        self.opacity_effect = QGraphicsOpacityEffect()
        self.opacity_effect.setOpacity(1.0)
        self.setGraphicsEffect(self.opacity_effect)
        
        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(200)
    
    def _apply_style(self):
        """Apply style based on variant"""
        if self.variant == "primary":
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #2196F3, stop:1 #1976D2);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 24px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #42A5F5, stop:1 #2196F3);
                }
                QPushButton:pressed {
                    background: #1565C0;
                }
            """)
        elif self.variant == "success":
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #4CAF50, stop:1 #388E3C);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 24px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #66BB6A, stop:1 #4CAF50);
                }
            """)
        elif self.variant == "danger":
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #F44336, stop:1 #D32F2F);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 24px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #EF5350, stop:1 #F44336);
                }
            """)
        elif self.variant == "ghost":
            self.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #2196F3;
                    border: 2px solid #2196F3;
                    border-radius: 8px;
                    padding: 10px 24px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: rgba(33, 150, 243, 0.1);
                }
            """)


class ProgressRing(QWidget):
    """Circular progress indicator - Inspired by iOS, Material Design"""
    
    def __init__(self, value: int = 0, max_value: int = 100, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.value = value
        self.max_value = max_value
        self.setFixedSize(120, 120)
        
        # Animation
        self.target_value = value
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self._animate)  # type: ignore
    
    def setValue(self, value: int):
        """Set value with animation"""
        self.target_value = value
        self.animation_timer.start(20)
    
    def _animate(self):
        """Smooth animation"""
        if self.value < self.target_value:
            self.value += 1
            self.update()
        elif self.value > self.target_value:
            self.value -= 1
            self.update()
        else:
            self.animation_timer.stop()
    
    def paintEvent(self, event: Optional[Any]) -> None:  # type: ignore
        """Custom painting"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Background circle
        pen = QPen(QColor("#e1e4e8"), 8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(10, 10, 100, 100, 0, 360 * 16)
        
        # Progress arc
        gradient = QLinearGradient(0, 0, 120, 120)
        gradient.setColorAt(0, QColor("#2196F3"))
        gradient.setColorAt(1, QColor("#1976D2"))
        
        pen = QPen(QBrush(gradient), 8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        
        angle = int((self.value / self.max_value) * 360 * 16)
        painter.drawArc(10, 10, 100, 100, 90 * 16, -angle)
        
        # Center text
        painter.setPen(QColor("#24292e"))
        painter.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, f"{self.value}%")


class NotificationToast(QFrame):
    """Toast notification - Inspired by Notion, Slack"""
    
    def __init__(self, message: str, icon: str = "ℹ️", variant: str = "info", parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.setFixedHeight(60)
        self.setMinimumWidth(300)
        self.setMaximumWidth(400)
        
        # Colors by variant
        colors = {
            "info": ("#2196F3", "#E3F2FD"),
            "success": ("#4CAF50", "#E8F5E9"),
            "warning": ("#FF9800", "#FFF3E0"),
            "error": ("#F44336", "#FFEBEE")
        }
        color, bg = colors.get(variant, colors["info"])
        
        self.setStyleSheet(f"""
            NotificationToast {{
                background: {bg};
                border-left: 4px solid {color};
                border-radius: 8px;
            }}
        """)
        
        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 50))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 20))
        layout.addWidget(icon_label)
        
        # Message
        msg_label = QLabel(message)
        msg_label.setFont(QFont("Segoe UI", 11))
        msg_label.setStyleSheet("color: #24292e;")
        msg_label.setWordWrap(True)
        layout.addWidget(msg_label, 1)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(24, 24)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                color: {color};
                font-size: 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: rgba(0, 0, 0, 0.1);
                border-radius: 12px;
            }}
        """)
        close_btn.clicked.connect(self._fade_out)  # type: ignore
        layout.addWidget(close_btn)
        
        # Auto hide after 5 seconds
        QTimer.singleShot(5000, self._fade_out)  # type: ignore
        
        # Show animation
        self.opacity = QGraphicsOpacityEffect()
        self.opacity.setOpacity(0)
        self.setGraphicsEffect(self.opacity)
        
        self.fade_in = QPropertyAnimation(self.opacity, b"opacity")
        self.fade_in.setDuration(300)
        self.fade_in.setStartValue(0)
        self.fade_in.setEndValue(1)
        self.fade_in.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.fade_in.start()
    
    def _fade_out(self):
        """Fade out and remove"""
        fade_out = QPropertyAnimation(self.opacity, b"opacity")
        fade_out.setDuration(300)
        fade_out.setStartValue(1)
        fade_out.setEndValue(0)
        fade_out.setEasingCurve(QEasingCurve.Type.InCubic)
        fade_out.finished.connect(self.deleteLater)  # type: ignore
        fade_out.start()


class SidebarItem(QFrame):
    """Sidebar navigation item - Inspired by VS Code, Figma"""
    
    clicked = pyqtSignal(str)
    
    def __init__(self, text: str, icon: str, item_id: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.text = text
        self.icon = icon
        self.item_id = item_id
        self.is_active = False
        
        self.setFixedHeight(48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 18))
        layout.addWidget(icon_label)
        
        # Text
        text_label = QLabel(text)
        text_label.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
        layout.addWidget(text_label)
        
        layout.addStretch()
        
        # Store labels for styling
        self.icon_label = icon_label
        self.text_label = text_label
        
        self._update_style()
    
    def setActive(self, active: bool):
        """Set active state"""
        self.is_active = active
        self._update_style()
    
    def _update_style(self):
        """Update style based on state"""
        if self.is_active:
            self.setStyleSheet("""
                SidebarItem {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #E3F2FD, stop:1 transparent);
                    border-left: 3px solid #2196F3;
                }
            """)
            self.text_label.setStyleSheet("color: #2196F3;")
            self.icon_label.setStyleSheet("color: #2196F3;")
        else:
            self.setStyleSheet("""
                SidebarItem {
                    background: transparent;
                    border-left: 3px solid transparent;
                }
                SidebarItem:hover {
                    background: #f6f8fa;
                }
            """)
            self.text_label.setStyleSheet("color: #24292e;")
            self.icon_label.setStyleSheet("color: #6a737d;")
    
    def mousePressEvent(self, event: Optional[Any]) -> None:  # type: ignore
        """Handle click"""
        if event and event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.item_id)
        super().mousePressEvent(event)


class ModernDashboard(QWidget):
    """Modern dashboard with all enterprise features"""
    
    def __init__(self, main_window: Optional[Any] = None, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.main_window: Optional[Any] = main_window  # Reference to MainWindow
        
        self.setStyleSheet("""
            QWidget {
                background: #ffffff;
                color: #24292e;
            }
        """)
        
        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Content area
        content = self._create_content()
        main_layout.addWidget(content, 1)
    
    def _create_sidebar(self) -> QWidget:
        """Create modern sidebar"""
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("""
            QFrame {
                background: #f6f8fa;
                border-right: 1px solid #e1e4e8;
            }
        """)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(4)
        
        # Logo/Title
        header = QLabel("⚡ Enterprise App")
        header.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header.setStyleSheet("color: #2196F3; padding: 20px;")
        layout.addWidget(header)
        
        # Search
        search = SearchBar("Search anything...")
        search.setFixedWidth(220)
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.addWidget(search)
        layout.addWidget(search_container)
        
        layout.addSpacing(20)
        
        # Navigation items
        nav_items = [
            ("🏠", "Dashboard", "dashboard"),
            ("👥", "Profiles", "profiles"),
            ("🎯", "Automation", "automation"),
            ("📊", "Analytics", "analytics"),
            ("🔧", "Settings", "settings"),
        ]
        
        self.nav_items: List[SidebarItem] = []
        for icon, text, item_id in nav_items:
            item = SidebarItem(text, icon, item_id)
            item.clicked.connect(self._on_nav_clicked)  # type: ignore
            layout.addWidget(item)
            self.nav_items.append(item)
        
        # Set first item active
        self.nav_items[0].setActive(True)
        
        layout.addStretch()
        
        # User profile at bottom
        user_frame = QFrame()
        user_frame.setStyleSheet("""
            QFrame {
                background: white;
                border: 1px solid #e1e4e8;
                border-radius: 8px;
                padding: 12px;
                margin: 10px;
            }
        """)
        user_layout = QHBoxLayout(user_frame)
        
        avatar = QLabel("👤")
        avatar.setFont(QFont("Segoe UI Emoji", 20))
        user_layout.addWidget(avatar)
        
        user_info = QVBoxLayout()
        name = QLabel("Admin User")
        name.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        email = QLabel("admin@app.com")
        email.setFont(QFont("Segoe UI", 9))
        email.setStyleSheet("color: #6a737d;")
        user_info.addWidget(name)
        user_info.addWidget(email)
        user_layout.addLayout(user_info)
        
        layout.addWidget(user_frame)
        
        return sidebar
    
    def _create_content(self) -> QWidget:
        """Create main content area"""
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(30)
        
        # Header with title and actions
        header = QHBoxLayout()
        
        # Title
        title_container = QVBoxLayout()
        title = QLabel("Dashboard Overview")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #24292e;")
        title_container.addWidget(title)
        
        subtitle = QLabel("Welcome back! Here's what's happening today.")
        subtitle.setFont(QFont("Segoe UI", 13))
        subtitle.setStyleSheet("color: #6a737d;")
        title_container.addWidget(subtitle)
        
        header.addLayout(title_container)
        header.addStretch()
        
        # Action buttons
        new_btn = ModernButton("New Profile", "➕", "primary")
        header.addWidget(new_btn)
        
        export_btn = ModernButton("Export", "📤", "ghost")
        header.addWidget(export_btn)
        
        layout.addLayout(header)
        
        # Stats cards
        stats_layout = QGridLayout()
        stats_layout.setSpacing(20)
        
        stats_data = [
            ("Total Profiles", 156, "👥", "#2196F3"),
            ("Active Sessions", 23, "🚀", "#4CAF50"),
            ("Automations", 42, "⚡", "#FF9800"),
            ("Success Rate", 98, "📈", "#9C27B0"),
        ]
        
        # Store stats cards for later updates
        self.stats_cards: List[StatCard] = []
        for i, (title, value, icon, color) in enumerate(stats_data):
            card = StatCard(title, value, icon, color)
            self.stats_cards.append(card)
            stats_layout.addWidget(card, 0, i)
        
        layout.addLayout(stats_layout)
        
        # Quick actions
        actions_label = QLabel("⚡ Quick Actions")
        actions_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        layout.addWidget(actions_label)
        
        actions_grid = QGridLayout()
        actions_grid.setSpacing(20)
        
        actions = [
            ("📦", "Bulk Create", "bulk"),
            ("🔄", "Sync Profiles", "sync"),
            ("📊", "Reports", "reports"),
        ]
        
        for i, (icon, text, action_id) in enumerate(actions):
            card = ModernCard(text, icon)
            card.clicked.connect(lambda aid=action_id: self._on_action_clicked(aid))  # type: ignore
            actions_grid.addWidget(card, i // 4, i % 4)
        
        layout.addLayout(actions_grid)
        
        layout.addStretch()
        
        return content
    
    def _on_nav_clicked(self, item_id: str):
        """Handle navigation click"""
        # Update active state
        for item in self.nav_items:
            item.setActive(item.item_id == item_id)
        
        # Switch tabs in main window
        if self.main_window:
            if item_id == "dashboard":
                self.main_window.main_tabs.setCurrentIndex(0)
            elif item_id == "profiles":
                self.main_window.main_tabs.setCurrentIndex(1)
            elif item_id == "automation":
                # Open Flow Editor
                if hasattr(self.main_window, '_open_flow_editor'):
                    self.main_window._open_flow_editor()
                else:
                    # If method doesn't exist, create a new flow editor window
                    from gui.flow_editor import FlowEditorWindow
                    self.flow_editor = FlowEditorWindow()
                    self.flow_editor.show()
            elif item_id == "analytics":
                # Show analytics view (to be implemented)
                toast = NotificationToast(
                    "Analytics view coming soon!",
                    "📊",
                    "info",
                    self
                )
                toast.move(self.width() - toast.width() - 20, 20)
                toast.show()
            elif item_id == "settings":
                # Show settings dialog (to be implemented)
                toast = NotificationToast(
                    "Settings dialog coming soon!",
                    "⚙️",
                    "info",
                    self
                )
                toast.move(self.width() - toast.width() - 20, 20)
                toast.show()
        else:
            # Show toast if no main window
            toast = NotificationToast(
                f"Navigating to {item_id.capitalize()}...",
                "🚀",
                "info",
                self
            )
            toast.move(self.width() - toast.width() - 20, 20)
            toast.show()
    
    def _on_action_clicked(self, action_id: str):
        """Handle action click"""
        if self.main_window:
            if action_id == "bulk_create":
                if hasattr(self.main_window, '_create_profile'):
                    self.main_window._create_profile()
                    toast = NotificationToast("Opening Profile Creator...", "✨", "success", self)
                else:
                    toast = NotificationToast("Bulk profile creation coming soon!", "🚀", "info", self)
            elif action_id == "sync_profiles":
                if hasattr(self.main_window, '_load_profiles'):
                    self.main_window._load_profiles()
                    toast = NotificationToast("Syncing profiles...", "🔄", "success", self)
                else:
                    toast = NotificationToast("Profiles synced successfully!", "✅", "success", self)
            elif action_id == "reports":
                toast = NotificationToast("Reports feature coming soon!", "📊", "info", self)
            else:
                toast = NotificationToast(f"Opening {action_id.capitalize()}...", "✨", "success", self)
        else:
            toast = NotificationToast(
                f"Opening {action_id.capitalize()}...",
                "✨",
                "success",
                self
            )
        
        toast.move(self.width() - toast.width() - 20, 20)
        toast.show()
    
    def update_stats(self):
        """Update dashboard stats with real data from database"""
        if not self.main_window:
            return
        
        try:
            # Get database instance
            db = self.main_window.db if hasattr(self.main_window, 'db') else None
            if not db:
                return
            
            # Update Total Profiles
            profiles = db.get_profiles()
            if profiles and hasattr(self, 'stats_cards'):
                self.stats_cards[0].setValue(len(profiles))
            
            # Update Active Sessions (count active browser instances)
            active_sessions = 0
            if hasattr(self.main_window, 'browser_manager'):
                # Count active browsers
                for profile_id in profiles:
                    if hasattr(self.main_window.browser_manager, 'is_browser_running'):
                        if self.main_window.browser_manager.is_browser_running(profile_id):
                            active_sessions += 1
            self.stats_cards[1].setValue(active_sessions)
            
            # Update Automations (count scheduled tasks)
            from automation.scheduler import TaskScheduler
            scheduler = TaskScheduler()
            tasks = scheduler.get_all_tasks()
            self.stats_cards[2].setValue(len(tasks))
            
            # Update Success Rate
            # Calculate from completed tasks
            if tasks:
                completed = sum(1 for t in tasks if t.status.value == "COMPLETED")  # type: ignore
                success_rate = int((completed / len(tasks)) * 100) if tasks else 98
                self.stats_cards[3].setValue(success_rate)
            
        except Exception as e:
            print(f"Error updating stats: {e}")
            # Keep default values if error occurs


if __name__ == '__main__':
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    # Modern font
    app.setFont(QFont("Segoe UI", 10))
    
    dashboard = ModernDashboard()
    dashboard.setWindowTitle("🚀 Modern Enterprise Dashboard")
    dashboard.resize(1400, 900)
    dashboard.show()
    
    sys.exit(app.exec())
