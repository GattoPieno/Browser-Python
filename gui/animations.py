"""
Animation utilities for smooth UI transitions and effects.
Provides fade, slide, scale animations and loading indicators.
"""

from PyQt6.QtCore import (
    QPropertyAnimation, QEasingCurve, QSequentialAnimationGroup,
    QParallelAnimationGroup, QTimer, QPoint, QSize
)
from PyQt6.QtWidgets import QGraphicsOpacityEffect, QWidget
from typing import Optional


class AnimationHelper:
    """Helper class for creating smooth animations."""
    
    @staticmethod
    def fade_in(widget: QWidget, duration: int = 300, start_opacity: float = 0.0) -> QPropertyAnimation:
        """
        Fade in animation for widget.
        
        Args:
            widget: Widget to animate
            duration: Animation duration in milliseconds
            start_opacity: Starting opacity (0.0 to 1.0)
        
        Returns:
            QPropertyAnimation object
        """
        # Create opacity effect if not exists
        if not widget.graphicsEffect():
            effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(effect)
        else:
            effect = widget.graphicsEffect()
        
        # Create animation
        animation = QPropertyAnimation(effect, b"opacity")
        animation.setDuration(duration)
        animation.setStartValue(start_opacity)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        return animation
    
    @staticmethod
    def fade_out(widget: QWidget, duration: int = 300, end_opacity: float = 0.0) -> QPropertyAnimation:
        """
        Fade out animation for widget.
        
        Args:
            widget: Widget to animate
            duration: Animation duration in milliseconds
            end_opacity: Ending opacity (0.0 to 1.0)
        
        Returns:
            QPropertyAnimation object
        """
        # Create opacity effect if not exists
        if not widget.graphicsEffect():
            effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(effect)
        else:
            effect = widget.graphicsEffect()
        
        # Create animation
        animation = QPropertyAnimation(effect, b"opacity")
        animation.setDuration(duration)
        animation.setStartValue(1.0)
        animation.setEndValue(end_opacity)
        animation.setEasingCurve(QEasingCurve.Type.InCubic)
        
        return animation
    
    @staticmethod
    def slide_in(widget: QWidget, direction: str = "bottom", duration: int = 400) -> QPropertyAnimation:
        """
        Slide in animation from specified direction.
        
        Args:
            widget: Widget to animate
            direction: "top", "bottom", "left", or "right"
            duration: Animation duration in milliseconds
        
        Returns:
            QPropertyAnimation object
        """
        animation = QPropertyAnimation(widget, b"pos")
        animation.setDuration(duration)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # Calculate start position based on direction
        final_pos = widget.pos()
        if direction == "bottom":
            start_pos = QPoint(final_pos.x(), final_pos.y() + 50)
        elif direction == "top":
            start_pos = QPoint(final_pos.x(), final_pos.y() - 50)
        elif direction == "left":
            start_pos = QPoint(final_pos.x() - 50, final_pos.y())
        else:  # right
            start_pos = QPoint(final_pos.x() + 50, final_pos.y())
        
        animation.setStartValue(start_pos)
        animation.setEndValue(final_pos)
        
        return animation
    
    @staticmethod
    def scale_in(widget: QWidget, duration: int = 300, start_scale: float = 0.9) -> QParallelAnimationGroup:
        """
        Scale in animation (zoom effect).
        
        Args:
            widget: Widget to animate
            duration: Animation duration in milliseconds
            start_scale: Starting scale factor (0.0 to 1.0)
        
        Returns:
            QParallelAnimationGroup with scale animations
        """
        group = QParallelAnimationGroup()
        
        # Size animation
        size_anim = QPropertyAnimation(widget, b"size")
        size_anim.setDuration(duration)
        final_size = widget.size()
        start_size = QSize(
            int(final_size.width() * start_scale),
            int(final_size.height() * start_scale)
        )
        size_anim.setStartValue(start_size)
        size_anim.setEndValue(final_size)
        size_anim.setEasingCurve(QEasingCurve.Type.OutBack)
        
        # Fade animation
        fade_anim = AnimationHelper.fade_in(widget, duration, 0.0)
        
        group.addAnimation(size_anim)
        group.addAnimation(fade_anim)
        
        return group
    
    @staticmethod
    def bounce_in(widget: QWidget, duration: int = 600) -> QSequentialAnimationGroup:
        """
        Bounce in animation effect.
        
        Args:
            widget: Widget to animate
            duration: Total animation duration in milliseconds
        
        Returns:
            QSequentialAnimationGroup with bounce effect
        """
        group = QSequentialAnimationGroup()
        
        # Create opacity effect
        if not widget.graphicsEffect():
            effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(effect)
        
        # Phase 1: Fade in + scale up
        phase1 = QParallelAnimationGroup()
        
        fade1 = QPropertyAnimation(widget.graphicsEffect(), b"opacity")
        fade1.setDuration(duration // 3)
        fade1.setStartValue(0.0)
        fade1.setEndValue(1.0)
        fade1.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        phase1.addAnimation(fade1)
        
        # Phase 2: Small bounce
        phase2 = QPropertyAnimation(widget.graphicsEffect(), b"opacity")
        phase2.setDuration(duration // 3)
        phase2.setStartValue(1.0)
        phase2.setEndValue(0.9)
        phase2.setEasingCurve(QEasingCurve.Type.InOutCubic)
        
        # Phase 3: Settle
        phase3 = QPropertyAnimation(widget.graphicsEffect(), b"opacity")
        phase3.setDuration(duration // 3)
        phase3.setStartValue(0.9)
        phase3.setEndValue(1.0)
        phase3.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        group.addAnimation(phase1)
        group.addAnimation(phase2)
        group.addAnimation(phase3)
        
        return group
    
    @staticmethod
    def shake(widget: QWidget, intensity: int = 10, duration: int = 400) -> QSequentialAnimationGroup:
        """
        Shake animation (useful for error indication).
        
        Args:
            widget: Widget to shake
            intensity: Shake distance in pixels
            duration: Total shake duration in milliseconds
        
        Returns:
            QSequentialAnimationGroup with shake effect
        """
        group = QSequentialAnimationGroup()
        original_pos = widget.pos()
        
        # Create shake sequence: right -> left -> center
        for offset in [intensity, -intensity, intensity // 2, -intensity // 2, 0]:
            anim = QPropertyAnimation(widget, b"pos")
            anim.setDuration(duration // 5)
            target_pos = QPoint(original_pos.x() + offset, original_pos.y())
            anim.setEndValue(target_pos)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            group.addAnimation(anim)
        
        return group


class LoadingSpinner:
    """
    Loading spinner animation for indicating background operations.
    Uses CSS animation with rotating effect.
    """
    
    @staticmethod
    def get_spinner_style() -> str:
        """Get CSS stylesheet for loading spinner."""
        return """
            QLabel#LoadingSpinner {
                background: transparent;
                color: #6366F1;
                font-size: 24px;
                font-weight: bold;
            }
        """
    
    def __init__(self, parent: Optional[QWidget] = None):
        """Initialize loading spinner."""
        self.parent = parent
        self.timer: Optional[QTimer] = None
        self.rotation = 0
    
    def start_animation(self, widget: QWidget) -> None:
        """
        Start spinner animation on widget.
        
        Args:
            widget: Widget to show spinner on
        """
        self.timer = QTimer()
        self.timer.timeout.connect(lambda: self._rotate(widget))  # type: ignore
        self.timer.start(50)  # Update every 50ms
    
    def stop_animation(self) -> None:
        """Stop spinner animation."""
        if self.timer:
            self.timer.stop()
            self.timer = None
    
    def _rotate(self, widget: QWidget) -> None:
        """Rotate widget (internal method)."""
        self.rotation = (self.rotation + 10) % 360
        # Note: Actual rotation would need QTransform, this is simplified


class DialogAnimation:
    """Utility class for animating dialog appearances."""
    
    @staticmethod
    def show_with_fade(dialog: QWidget, duration: int = 250) -> None:
        """
        Show dialog with fade-in animation.
        
        Args:
            dialog: Dialog to show
            duration: Animation duration in milliseconds
        """
        dialog.show()
        animation = AnimationHelper.fade_in(dialog, duration, 0.0)
        animation.start()
    
    @staticmethod
    def show_with_scale(dialog: QWidget, duration: int = 300) -> None:
        """
        Show dialog with scale-in animation.
        
        Args:
            dialog: Dialog to show
            duration: Animation duration in milliseconds
        """
        dialog.show()
        animation = AnimationHelper.scale_in(dialog, duration, 0.8)
        animation.start()
    
    @staticmethod
    def show_with_slide(dialog: QWidget, direction: str = "bottom", duration: int = 350) -> None:
        """
        Show dialog with slide-in animation.
        
        Args:
            dialog: Dialog to show
            direction: Slide direction ("top", "bottom", "left", "right")
            duration: Animation duration in milliseconds
        """
        dialog.show()
        
        # Combine fade + slide
        group = QParallelAnimationGroup()
        fade_anim = AnimationHelper.fade_in(dialog, duration, 0.0)
        slide_anim = AnimationHelper.slide_in(dialog, direction, duration)
        
        group.addAnimation(fade_anim)
        group.addAnimation(slide_anim)
        group.start()


class ButtonAnimation:
    """Utility class for button hover/click animations."""
    
    @staticmethod
    def pulse_on_click(button: QWidget, duration: int = 200) -> None:
        """
        Pulse animation when button is clicked.
        
        Args:
            button: Button widget to animate
            duration: Animation duration in milliseconds
        """
        # Create scale-down then scale-up effect
        group = QSequentialAnimationGroup()
        
        # Scale down
        down_anim = QPropertyAnimation(button, b"size")
        down_anim.setDuration(duration // 2)
        original_size = button.size()
        smaller_size = QSize(
            int(original_size.width() * 0.95),
            int(original_size.height() * 0.95)
        )
        down_anim.setEndValue(smaller_size)
        down_anim.setEasingCurve(QEasingCurve.Type.InCubic)
        
        # Scale back up
        up_anim = QPropertyAnimation(button, b"size")
        up_anim.setDuration(duration // 2)
        up_anim.setEndValue(original_size)
        up_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        group.addAnimation(down_anim)
        group.addAnimation(up_anim)
        group.start()


class ProgressAnimation:
    """
    Smooth progress bar animations.
    """
    
    @staticmethod
    def animate_progress(progress_bar: QWidget, target_value: int, duration: int = 500) -> QPropertyAnimation:
        """
        Animate progress bar to target value.
        
        Args:
            progress_bar: QProgressBar widget
            target_value: Target progress value (0-100)
            duration: Animation duration in milliseconds
        
        Returns:
            QPropertyAnimation object
        """
        animation = QPropertyAnimation(progress_bar, b"value")
        animation.setDuration(duration)
        animation.setEndValue(target_value)
        animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        return animation


# Convenience functions for quick animations
def fade_in_widget(widget: QWidget, duration: int = 300) -> None:
    """Quick fade-in animation."""
    anim = AnimationHelper.fade_in(widget, duration)
    anim.start()

def fade_out_widget(widget: QWidget, duration: int = 300) -> None:
    """Quick fade-out animation."""
    anim = AnimationHelper.fade_out(widget, duration)
    anim.start()

def shake_widget(widget: QWidget) -> None:
    """Quick shake animation for errors."""
    anim = AnimationHelper.shake(widget)
    anim.start()

def bounce_widget(widget: QWidget) -> None:
    """Quick bounce animation."""
    anim = AnimationHelper.bounce_in(widget)
    anim.start()
