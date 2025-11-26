"""
Shared styling constants and functions for consistent UI across the application.
All modern UI components use these shared styles.
"""
from typing import Any

# ============= Color Palette (Light Theme) =============
# Primary Colors
PRIMARY = "#6366F1"      # Indigo
SECONDARY = "#8B5CF6"    # Purple
ACCENT = "#10B981"       # Emerald
DANGER = "#EF4444"       # Red
WARNING = "#F59E0B"      # Amber
SUCCESS = "#22C55E"      # Green

# Background Colors (Light Theme)
BG_DARK = "#FFFFFF"      # White
BG_MEDIUM = "#F8FAFC"    # Slate 50
BG_LIGHT = "#F1F5F9"     # Slate 100
CARD_BG = "#FFFFFF"      # Card background
CARD_HOVER = "#F8FAFC"   # Card hover state

# Text Colors (Light Theme)
TEXT_PRIMARY = "#0F172A"    # Slate 900
TEXT_SECONDARY = "#475569"  # Slate 600
TEXT_MUTED = "#64748B"      # Slate 500

# Border Colors (Light Theme)
BORDER = "#E2E8F0"       # Slate 200
BORDER_LIGHT = "#CBD5E1" # Slate 300

# Gradients
GRADIENT_PRIMARY = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6366F1, stop:1 #8B5CF6)"
GRADIENT_SUCCESS = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10B981, stop:1 #22C55E)"
GRADIENT_DANGER = "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #EF4444, stop:1 #F87171)"


# ============= Shared Stylesheets =============

def get_dialog_stylesheet() -> str:
    """Get consistent stylesheet for all dialogs with smooth animations."""
    return f"""
        /* ========== SMOOTH TRANSITIONS FOR ALL ELEMENTS ========== */
        * {{
            outline: none;
        }}
        
        /* Add smooth transitions to all interactive elements */
        QWidget {{
            /* Smooth property changes */
        }}
        
        QWidget:focus {{
            outline: none;
        }}
        
        QDialog {{
            background: {BG_DARK};
            color: {TEXT_PRIMARY};
        }}
        QLabel {{
            color: {TEXT_SECONDARY};
            font-weight: 500;
        }}
        QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
            background: {BG_MEDIUM};
            color: {TEXT_PRIMARY};
            border: 2px solid {BORDER};
            border-radius: 8px;
            padding: 8px;
            min-height: 24px;
            outline: none;
        }}
        QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{
            border-color: {BORDER_LIGHT};
            background: {BG_LIGHT};
        }}
        QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
            border-color: {PRIMARY};
            background: {BG_DARK};
            outline: none;
        }}
        QTextEdit {{
            background: {BG_MEDIUM};
            color: {TEXT_PRIMARY};
            border: 2px solid {BORDER};
            border-radius: 8px;
            padding: 8px;
            outline: none;
        }}
        QTextEdit:hover {{
            border-color: {BORDER_LIGHT};
        }}
        QTextEdit:focus {{
            border-color: {PRIMARY};
            outline: none;
        }}
        QCheckBox {{
            color: {TEXT_PRIMARY};
            spacing: 8px;
            outline: none;
        }}
        QCheckBox::indicator {{
            width: 20px;
            height: 20px;
            border: 2px solid {BORDER};
            border-radius: 4px;
            background: {BG_MEDIUM};
        }}
        QCheckBox::indicator:hover {{
            border-color: {BORDER_LIGHT};
            background: {BG_LIGHT};
        }}
        QCheckBox::indicator:checked {{
            background: {PRIMARY};
            border-color: {PRIMARY};
        }}
        QCheckBox::indicator:checked:hover {{
            background: {SECONDARY};
            border-color: {SECONDARY};
        }}
        QPushButton {{
            background: {BG_LIGHT};
            color: {TEXT_PRIMARY};
            border: 1px solid {BORDER};
            border-radius: 8px;
            padding: 10px 20px;
            font-weight: 600;
            min-width: 100px;
            outline: none;
        }}
        QPushButton:hover {{
            background: {CARD_HOVER};
        }}
        QPushButton:pressed {{
            background: {BORDER};
        }}
        QPushButton:focus {{
            outline: none;
        }}
        QPushButton#primary, QPushButton[text="Save"], QPushButton[text="OK"] {{
            background: {GRADIENT_PRIMARY};
            color: white;
            border: none;
            font-weight: 700;
            outline: none;
        }}
        QPushButton#primary:hover, QPushButton[text="Save"]:hover, QPushButton[text="OK"]:hover {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7C3AED, stop:1 #A855F7);
        }}
        QGroupBox {{
            color: {TEXT_PRIMARY};
            border: 2px solid {BORDER};
            border-radius: 12px;
            margin-top: 20px;
            margin-bottom: 8px;
            padding: 20px 16px 16px 16px;
            font-weight: 600;
            font-size: 11pt;
            outline: none;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 4px 12px;
            background: {BG_DARK};
            color: {PRIMARY};
            border-radius: 6px;
        }}
        QComboBox::drop-down {{
            border: none;
            width: 20px;
        }}
        QComboBox::down-arrow {{
            width: 12px;
            height: 12px;
        }}
        QScrollArea {{
            background: transparent;
            border: none;
            outline: none;
        }}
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
        }}
        QScrollBar::handle:vertical:hover {{
            background: {CARD_HOVER};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        QTableWidget, QTableView {{
            outline: none;
        }}
        QTableWidget::item:focus, QTableView::item:focus {{
            outline: none;
        }}
        QTabWidget::pane {{
            outline: none;
        }}
        QTabBar::tab:focus {{
            outline: none;
        }}
    """


def get_message_box_stylesheet() -> str:
    """Get consistent stylesheet for message boxes."""
    return f"""
        /* ========== DISABLE FOCUS OUTLINE ========== */
        * {{
            outline: none;
        }}
        
        QMessageBox {{
            background: {BG_DARK};
            color: {TEXT_PRIMARY};
        }}
        QMessageBox QLabel {{
            color: {TEXT_PRIMARY};
            min-width: 300px;
        }}
        QMessageBox QPushButton {{
            background: {BG_LIGHT};
            color: {TEXT_PRIMARY};
            border: 1px solid {BORDER};
            border-radius: 6px;
            padding: 8px 16px;
            min-width: 80px;
            font-weight: 600;
            outline: none;
        }}
        QMessageBox QPushButton:hover {{
            background: {CARD_HOVER};
            border-color: {PRIMARY};
        }}
        QMessageBox QPushButton:pressed {{
            background: {BORDER};
        }}
        QMessageBox QPushButton:focus {{
            outline: none;
        }}
        QMessageBox QPushButton[text="OK"], 
        QMessageBox QPushButton[text="Yes"] {{
            background: {GRADIENT_PRIMARY};
            border: none;
            outline: none;
        }}
        QMessageBox QPushButton[text="OK"]:hover,
        QMessageBox QPushButton[text="Yes"]:hover {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7C3AED, stop:1 #A855F7);
        }}
    """


def style_message_box(msg_box: Any, icon_type: str = "info") -> None:
    """
    Apply consistent styling to a QMessageBox.
    
    Args:
        msg_box: QMessageBox instance
        icon_type: Type of message - "info", "warning", "error", "question", "success"
    """
    msg_box.setStyleSheet(get_message_box_stylesheet())  # type: ignore
    
    # Set appropriate icon emoji based on type
    icons = {
        "info": "ℹ️",
        "warning": "⚠️",
        "error": "❌",
        "question": "❓",
        "success": "✅"
    }
    
    if icon_type in icons:
        current_title = msg_box.windowTitle()  # type: ignore
        if not current_title.startswith(tuple(icons.values())):  # type: ignore
            msg_box.setWindowTitle(f"{icons[icon_type]} {current_title}")  # type: ignore


def create_styled_separator() -> Any:
    """Create a styled horizontal separator line."""
    from PyQt6.QtWidgets import QWidget
    separator = QWidget()
    separator.setFixedHeight(1)
    separator.setStyleSheet(f"background: {BORDER};")
    return separator
