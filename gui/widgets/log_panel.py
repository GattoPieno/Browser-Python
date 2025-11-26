from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame
)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import pyqtSignal

class LogPanel(QWidget):
    """Real-time log panel displaying node execution results and variable states."""

    log_node_signal = pyqtSignal(str, str, int, str)
    append_log_signal = pyqtSignal(str)
    update_variables_signal = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Flow Execution Log")
        self.setMinimumHeight(300)
        self.setStyleSheet("""
            QLabel { font-size: 13px; }
            QPushButton { background-color: #f0f0f0; padding: 5px 12px; border-radius: 6px; }
            QPushButton:hover { background-color: #e0e0e0; }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.setContentsMargins(8, 8, 8, 8)

        # --- Title bar ---
        title_bar = QHBoxLayout()
        self.title_label = QLabel("🪄 Flow Execution Log")
        self.clear_btn = QPushButton("🧹 Clear")
        self.close_btn = QPushButton("✖")
        self.close_btn.setFixedWidth(32)
        title_bar.addWidget(self.title_label)
        title_bar.addStretch()
        title_bar.addWidget(self.clear_btn)
        title_bar.addWidget(self.close_btn)
        layout.addLayout(title_bar)

        self.clear_btn.clicked.connect(self.clear_logs)
        self.close_btn.clicked.connect(self.hide)

        # Connect signals to slots
        self.log_node_signal.connect(self._log_node_slot)
        self.append_log_signal.connect(self._append_log_slot)
        self.update_variables_signal.connect(self._update_variables_slot)

        # --- Node log table ---
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Node", "Status", "Duration (ms)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        # --- Error & Info area ---
        self.error_box = QTextEdit()
        self.error_box.setPlaceholderText("Logs will appear here...")
        self.error_box.setReadOnly(True)
        self.error_box.setMinimumHeight(100)
        layout.addWidget(QLabel("Detailed Log"))
        layout.addWidget(self.error_box)

        # --- Variables state ---
        var_frame = QFrame()
        var_layout = QVBoxLayout(var_frame)
        var_layout.addWidget(QLabel("Variables state"))
        self.vars_box = QTextEdit()
        self.vars_box.setReadOnly(True)
        var_layout.addWidget(self.vars_box)
        layout.addWidget(var_frame)

        # --- Auto scroll ---
        self._auto_scroll = True

    # -----------------------------
    # Public API for Flow Runner (thread-safe)
    # -----------------------------
    def log_node(self, name: str, status: str, duration_ms: int, error: str = ""):
        self.log_node_signal.emit(name, status, duration_ms, error)

    def append_log(self, message: str):
        self.append_log_signal.emit(message)

    def update_variables(self, vars_dict: dict):
        self.update_variables_signal.emit(vars_dict)

    def clear_logs(self):
        self.table.setRowCount(0)
        self.error_box.clear()
        self.vars_box.clear()

    # -----------------------------
    # Slots for UI update (main thread)
    # -----------------------------
    def _log_node_slot(self, name: str, status: str, duration_ms: int, error: str = ""):
        row = self.table.rowCount()
        self.table.insertRow(row)

        node_item = QTableWidgetItem(name)
        status_item = QTableWidgetItem(status)
        time_item = QTableWidgetItem(str(duration_ms))

        # Color coding
        if status.lower() == "success":
            status_item.setForeground(QColor("#2ecc71"))
        elif status.lower() == "failed":
            status_item.setForeground(QColor("#e74c3c"))
        else:
            status_item.setForeground(QColor("#f39c12"))

        self.table.setItem(row, 0, node_item)
        self.table.setItem(row, 1, status_item)
        self.table.setItem(row, 2, time_item)

        if error:
            self.append_log_signal.emit(f"[Error] {name}: {error}")

    def _append_log_slot(self, message: str):
        self.error_box.append(message)
        if self._auto_scroll:
            self.error_box.moveCursor(self.error_box.textCursor().MoveOperation.End)

    def _update_variables_slot(self, vars_dict: dict):
        txt = "\n".join(f"{k} = {v}" for k, v in vars_dict.items())
        self.vars_box.setPlainText(txt)