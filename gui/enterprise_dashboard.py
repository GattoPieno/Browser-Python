"""
Enterprise-Grade Dashboard - Professional Design
Inspired by: Salesforce, HubSpot, Notion, Linear, Monday.com
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGraphicsDropShadowEffect, QScrollArea,
    QGridLayout, QProgressBar
)
from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QRect, QPointF
)
from PyQt6.QtGui import (
    QFont, QColor, QPainter, QPen, QBrush,
    QLinearGradient, QPainterPath
)
from typing import List, Any, Optional



class MetricCard(QFrame):
    """Compact MetricCard with smaller icon and value"""
    
    def __init__(self, title: str, value: str, change: str, icon: str, 
                 color: str, trend: Optional[List[int]] = None, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.title = title
        self.value = value
        self.change = change
        self.icon = icon
        self.color = color
        self.trend_data = trend or []
        
        # Card height
        self.setFixedHeight(110)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)
        
        self.setStyleSheet(f"""
            MetricCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #ffffff, stop:1 #fafbfc);
                border: 1px solid #e1e4e8;
                border-radius: 12px;
                border-left: 3px solid {color};
            }}
            MetricCard:hover {{
                background: #ffffff;
                border: 1px solid {color};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Icon container
        icon_container = QLabel()
        icon_container.setFixedSize(30, 30)
        icon_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_container.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 {color}20, stop:1 {color}10);
            border-radius: 6px;
        """)
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 14))  
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.addWidget(icon_label)
        
        header_layout.addWidget(icon_container)
        header_layout.addStretch()
        
        # Change indicator
        change_label = QLabel(change)
        change_label.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold)) 
        is_positive = "+" in change or "↑" in change
        change_color = "#10b981" if is_positive else "#ef4444"
        change_label.setStyleSheet(f"""
            color: {change_color};
            background: {change_color}15;
            padding: 2px 6px;
            border-radius: 5px;
        """)
        header_layout.addWidget(change_label)
        
        layout.addLayout(header_layout)
        
        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 8))
        title_label.setStyleSheet("color: #6b7280; font-weight: 500;")
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(value)
        value_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))  
        value_label.setStyleSheet("color: #111827;")
        layout.addWidget(value_label)
        
        # Mini chart
        if self.trend_data:
            chart_widget = MiniLineChart(self.trend_data, color)
            chart_widget.setFixedHeight(25)  # giảm chiều cao chart
            layout.addWidget(chart_widget)
        
        layout.addStretch()
        
        # Hover animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(200)


class MiniLineChart(QWidget):
    """Mini sparkline chart"""
    
    def __init__(self, data: List[int], color: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.data = data
        self.color = QColor(color)
        self.setMinimumHeight(40)
    
    def paintEvent(self, event: Optional[Any]) -> None:  # type: ignore
        """Paint the sparkline chart"""
        if not self.data or len(self.data) < 2:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        padding = 5
        
        # Calculate scaling
        max_val = max(self.data)
        min_val = min(self.data)
        value_range = max_val - min_val if max_val != min_val else 1
        
        # Calculate points
        points: List[QPointF] = []
        x_step = (width - 2 * padding) / (len(self.data) - 1)
        
        for i, val in enumerate(self.data):
            x = padding + i * x_step
            y = height - padding - ((val - min_val) / value_range) * (height - 2 * padding)
            points.append(QPointF(x, y))
        
        # Draw gradient fill
        path = QPainterPath()
        path.moveTo(points[0].x(), height)
        path.lineTo(points[0])
        
        for point in points[1:]:
            path.lineTo(point)
        
        path.lineTo(points[-1].x(), height)
        path.closeSubpath()
        
        gradient = QLinearGradient(0, 0, 0, height)
        color = self.color
        gradient.setColorAt(0, QColor(color.red(), color.green(), color.blue(), 80))
        gradient.setColorAt(1, QColor(color.red(), color.green(), color.blue(), 10))
        
        painter.fillPath(path, QBrush(gradient))
        
        # Draw line
        pen = QPen(self.color, 2)
        painter.setPen(pen)
        
        for i in range(len(points) - 1):
            painter.drawLine(points[i], points[i + 1])


class ProgressCard(QFrame):
    """Card with circular progress indicator"""

    def __init__(self, title: str, value: int, target: int, color: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.title = title
        self.value = value
        self.target = target
        self.color = color
        self.current_progress: float = 0.0

        self.setFixedSize(180, 180)

        # Bỏ shadow và viền
        self.setStyleSheet("""
            ProgressCard {
                background: transparent;
                border: none;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Progress widget
        self.progress_widget = QWidget()
        self.progress_widget.setFixedSize(100, 100)
        layout.addWidget(self.progress_widget, alignment=Qt.AlignmentFlag.AlignCenter)

        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #374151;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Value
        percent = int((value / target * 100) if target > 0 else 0)
        value_label = QLabel(f"{percent}%")
        value_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(value_label)

        # Animate progress
        self.timer = QTimer()
        self.timer.timeout.connect(self._animate_progress)  # Kết nối đúng
        self.target_progress = percent
        self.animation_step = percent / 50  # 50 steps
        self.timer.start(20)  # 20ms intervals

    def _animate_progress(self) -> None:
        """Animate progress incrementally"""
        if self.current_progress < self.target_progress:
            self.current_progress = min(
                self.current_progress + self.animation_step,
                self.target_progress
            )
            self.update()
        else:
            self.timer.stop()

    def getProgress(self) -> float:
        return self.current_progress

    def setProgress(self, value: float) -> None:
        self.current_progress = value
        self.update()

    progress = property(getProgress, setProgress)

    def paintEvent(self, event: Optional[Any]) -> None:
        """Paint the circular progress indicator"""
        super().paintEvent(event)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = self.progress_widget.geometry().center()
        radius = 40

        # Background circle
        pen = QPen(QColor("#e5e7eb"), 8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(
            center.x() - radius, center.y() - radius,
            radius * 2, radius * 2,
            90 * 16, -360 * 16
        )

        # Progress arc
        pen = QPen(QColor(self.color), 8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)

        span_angle = -int(self.current_progress * 3.6 * 16)
        painter.drawArc(
            center.x() - radius, center.y() - radius,
            radius * 2, radius * 2,
            90 * 16, span_angle
        )



class ActivityItem(QFrame):
    """Activity timeline item"""
    
    def __init__(self, title: str, time: str, icon: str, color: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.setStyleSheet("""
            ActivityItem {
                background: transparent;
                border: none;
                border-left: 2px solid #e5e7eb;
                margin-left: 20px;
            }
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(15)
        
        # Icon dot
        icon_container = QLabel()
        icon_container.setFixedSize(40, 40)
        icon_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_container.setStyleSheet(f"""
            background: {color};
            border-radius: 20px;
            border: 3px solid white;
            font-size: 16px;
        """)
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 14))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.addWidget(icon_label)
        
        layout.addWidget(icon_container)
        
        # Content
        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #111827;")
        content_layout.addWidget(title_label)
        
        time_label = QLabel(time)
        time_label.setFont(QFont("Segoe UI", 9))
        time_label.setStyleSheet("color: #9ca3af;")
        content_layout.addWidget(time_label)
        
        layout.addLayout(content_layout)
        layout.addStretch()


class StatisticBar(QFrame):
    """Horizontal statistic bar with label"""
    
    def __init__(self, label: str, value: int, max_value: int, color: str, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self.setStyleSheet("""
            StatisticBar {
                background: transparent;
                border: none;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 8)
        layout.setSpacing(8)
        
        # Label and value
        header_layout = QHBoxLayout()
        
        label_widget = QLabel(label)
        label_widget.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        label_widget.setStyleSheet("color: #374151;")
        header_layout.addWidget(label_widget)
        
        header_layout.addStretch()
        
        value_widget = QLabel(f"{value}/{max_value}")
        value_widget.setFont(QFont("Segoe UI", 10))
        value_widget.setStyleSheet("color: #6b7280;")
        header_layout.addWidget(value_widget)
        
        layout.addLayout(header_layout)
        
        # Progress bar
        progress = QProgressBar()
        progress.setRange(0, max_value)
        progress.setValue(value)
        progress.setTextVisible(False)
        progress.setFixedHeight(10)
        progress.setStyleSheet(f"""
            QProgressBar {{
                background: #f3f4f6;
                border-radius: 5px;
                border: none;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {color}, stop:1 {color}80);
                border-radius: 5px;
            }}
        """)
        layout.addWidget(progress)


class EnterpriseDashboard(QWidget):
    """Enterprise-grade dashboard with comprehensive metrics"""
    
    def __init__(self, main_window: Optional[Any] = None, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.main_window = main_window
        
        self.setStyleSheet("""
            QWidget {
                background: #f9fafb;
                color: #111827;
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #f3f4f6;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: #d1d5db;
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #9ca3af;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Content widget
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(40, 30, 40, 30)
        content_layout.setSpacing(30)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Title section
        title_layout = QVBoxLayout()
        
        greeting = QLabel("👋 Welcome back!")
        greeting.setFont(QFont("Segoe UI", 14))
        greeting.setStyleSheet("color: #6b7280;")
        title_layout.addWidget(greeting)
        
        title = QLabel("Dashboard Overview")
        title.setFont(QFont("Segoe UI", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827;")
        title_layout.addWidget(title)
        
        subtitle = QLabel("Monitor your browser profiles and automation performance")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet("color: #9ca3af;")
        title_layout.addWidget(subtitle)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Quick actions in header
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)
        
        refresh_btn = self._create_header_button("🔄", "Refresh")
        export_btn = self._create_header_button("📊", "Export")
        settings_btn = self._create_header_button("⚙️", "Settings")
        
        actions_layout.addWidget(refresh_btn)
        actions_layout.addWidget(export_btn)
        actions_layout.addWidget(settings_btn)
        
        header_layout.addLayout(actions_layout)
        
        content_layout.addLayout(header_layout)
        
        # Key metrics grid
        metrics_grid = QGridLayout()
        metrics_grid.setSpacing(20)
        
        # Sample trend data

        
        
        trend_up = [45, 52, 48, 61, 59, 67, 73, 78, 75, 82, 88, 95]
        trend_stable = [50, 51, 49, 52, 50, 53, 51, 52, 50, 51, 52, 50]
        trend_down = [80, 75, 78, 70, 68, 65, 62, 58, 60, 55, 52, 48]
        
        metrics = [
            MetricCard("Total Browser Profiles", "156", "+12.5% ↑", "👥", "#3b82f6", trend_up),
            MetricCard("Active Sessions", "23", "+8.3% ↑", "🚀", "#10b981", trend_stable),
            MetricCard("Automations Running", "42", "0% →", "⚡", "#f59e0b", trend_stable),
            MetricCard("Success Rate", "98.5%", "+2.1% ↑", "📈", "#8b5cf6", trend_up),
            MetricCard("Total Executions", "1,284", "+23.4% ↑", "🎯", "#06b6d4", trend_up),
            MetricCard("Failed Tasks", "12", "-15.2% ↓", "⚠️", "#ef4444", trend_down),
            MetricCard("Avg Response Time", "1.2s", "-8.5% ↓", "⏱️", "#ec4899", trend_down),
            MetricCard("Data Processed", "2.4 GB", "+18.9% ↑", "💾", "#14b8a6", trend_up),
        ]
        
        
        
        
        for i, metric in enumerate(metrics):
            row = i // 4
            col = i % 4
            metrics_grid.addWidget(metric, row, col)
        
        content_layout.addLayout(metrics_grid)

        
        # Charts row
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)
        
        # Left: Activity timeline
        activity_card = self._create_section_card("Recent Activity", "📋")
        activity_layout = activity_card.layout()
        
        if activity_layout and isinstance(activity_layout, QVBoxLayout):
            activities = [
                ("Profile #142 created successfully", "2 minutes ago", "✅", "#10b981"),
                ("Automation 'Login Flow' completed", "15 minutes ago", "🎯", "#3b82f6"),
                ("5 profiles synced with proxy", "1 hour ago", "🔄", "#f59e0b"),
                ("Data export completed", "2 hours ago", "📊", "#8b5cf6"),
                ("System backup successful", "3 hours ago", "💾", "#06b6d4"),
            ]
            
            for title, time, icon, color in activities:
                activity_layout.addWidget(ActivityItem(title, time, icon, color))
            
            activity_layout.addStretch()
        charts_layout.addWidget(activity_card, stretch=1)
        
        # Right: Progress indicators
        progress_card = self._create_section_card("Goals Progress", "🎯")
        progress_layout = progress_card.layout()
        
        if progress_layout and isinstance(progress_layout, QVBoxLayout):
            # Progress circles row
            circles_layout = QHBoxLayout()
            circles_layout.setSpacing(15)
            
            circles_layout.addWidget(ProgressCard("Profiles", 156, 200, "#3b82f6"))
            circles_layout.addWidget(ProgressCard("Automations", 42, 50, "#10b981"))
            circles_layout.addWidget(ProgressCard("Success", 98, 100, "#8b5cf6"))
            circles_layout.addStretch()
            
            progress_layout.addLayout(circles_layout)
            
            # Statistics bars
            bars_container = QWidget()
            bars_container.setStyleSheet("background: #f9fafb; border-radius: 12px; padding: 15px;")
            bars_layout = QVBoxLayout(bars_container)
            bars_layout.setSpacing(0)
            
            bars_layout.addWidget(StatisticBar("Chrome Profiles", 89, 156, "#3b82f6"))
            bars_layout.addWidget(StatisticBar("Firefox Profiles", 45, 156, "#f59e0b"))
            bars_layout.addWidget(StatisticBar("Edge Profiles", 22, 156, "#06b6d4"))
            
            progress_layout.addWidget(bars_container)
            progress_layout.addStretch()
        
        charts_layout.addWidget(progress_card, stretch=1)
        
        content_layout.addLayout(charts_layout)
        
        # Bottom row: Quick stats
        quick_stats_layout = QHBoxLayout()
        quick_stats_layout.setSpacing(20)
        
        # System health
        health_card = self._create_small_stat_card("System Health", "Excellent", "💚", "#10b981")
        quick_stats_layout.addWidget(health_card)
        
        # Uptime
        uptime_card = self._create_small_stat_card("Uptime", "99.9%", "⚡", "#3b82f6")
        quick_stats_layout.addWidget(uptime_card)
        
        # Storage
        storage_card = self._create_small_stat_card("Storage Used", "45.2 GB", "💾", "#8b5cf6")
        quick_stats_layout.addWidget(storage_card)
        
        # API calls
        api_card = self._create_small_stat_card("API Calls Today", "2,451", "🌐", "#f59e0b")
        quick_stats_layout.addWidget(api_card)
        
        content_layout.addLayout(quick_stats_layout)
        
        content_layout.addStretch()
        
        scroll.setWidget(content)
        main_layout.addWidget(scroll)
    
    def _create_header_button(self, icon: str, text: str) -> QPushButton:
        """Create header action button"""
        btn = QPushButton(f"{icon} {text}")
        btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedHeight(40)
        btn.setStyleSheet("""
            QPushButton {
                background: white;
                color: #374151;
                border: 1px solid #e5e7eb;
                border-radius: 10px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background: #f3f4f6;
                border-color: #3b82f6;
            }
            QPushButton:pressed {
                background: #e5e7eb;
            }
        """)
        return btn
    
    def _create_section_card(self, title: str, icon: str) -> QFrame:
        """Create a section card container"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                
                border-radius: 16px;
            }
        """)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 4)
        card.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        # Header
        header_layout = QHBoxLayout()
        
        title_label = QLabel(f"{icon} {title}")
        title_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #111827;")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        return card
    
    def _create_small_stat_card(self, title: str, value: str, icon: str, color: str) -> QFrame:
        """Create small statistic card without shadow and fully visible icon"""
        card = QFrame()
        card.setFixedHeight(120)
        
        # Bỏ shadow
        # shadow = QGraphicsDropShadowEffect()
        # shadow.setBlurRadius(15)
        # shadow.setColor(QColor(0, 0, 0, 25))
        # shadow.setOffset(0, 3)
        # card.setGraphicsEffect(shadow)
        
        # Style card
        
        
        # Layout chính
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)  
        layout.setSpacing(5)  
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 28))  
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)  # căn giữa icon
        layout.addWidget(icon_label)
        
        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 10))
        title_label.setStyleSheet("color: #6b7280;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(value)
        value_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(value_label)
        
        layout.addStretch()
        
        return card
    
    def update_stats(self) -> None:
        """Update dashboard statistics with real data"""
        if not self.main_window:
            return
        
        try:
            # Get database instance
            db = self.main_window.db if hasattr(self.main_window, 'db') else None  # type: ignore
            if not db:
                return
            
            # Update metrics with real data
            profiles = db.get_profiles()  # type: ignore
            _total_profiles = len(profiles)
            
            # Update first card (Total Profiles)
            if hasattr(self, 'metric_cards') and len(self.metric_cards) > 0:
                # Create new card with updated value
                # Note: In a real implementation, you'd update the label text
                # For now, we'll just track the value
                pass
            
        except Exception as e:
            print(f"Error updating dashboard stats: {e}")


if __name__ == '__main__':
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    
    dashboard = EnterpriseDashboard()
    dashboard.setWindowTitle("🚀 Enterprise Dashboard")
    dashboard.resize(1600, 1000)
    dashboard.show()
    
    sys.exit(app.exec())
