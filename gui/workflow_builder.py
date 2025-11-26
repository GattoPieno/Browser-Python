"""
Workflow Builder - Build complex automation workflows with conditions and loops
"""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QTextEdit, QFileDialog,
    QMessageBox, QGroupBox, QComboBox, QLineEdit, QSpinBox,
    QDialog, QDialogButtonBox, QFormLayout
)
import json

from gui.styles import (
    PRIMARY,
    BG_DARK, CARD_BG,
    TEXT_PRIMARY,
    BORDER
)


class WorkflowBuilder(QWidget):
    """Visual workflow builder for creating complex automation workflows"""
    
    workflow_saved = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.workflow_steps = []
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Title
        title = QLabel("🔧 Workflow Builder")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; padding: 12px;")
        layout.addWidget(title)
        
        # Workflow info
        info_group = QGroupBox("Workflow Information")
        info_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 16px;
                margin-top: 10px;
                font-weight: 600;
                color: {TEXT_PRIMARY};
            }}
        """)
        
        info_layout = QFormLayout()
        
        self.workflow_name = QLineEdit()
        self.workflow_name.setPlaceholderText("My Automation Workflow")
        self.workflow_name.setStyleSheet(f"""
            QLineEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 8px;
            }}
        """)
        info_layout.addRow("Name:", self.workflow_name)
        
        self.workflow_desc = QTextEdit()
        self.workflow_desc.setPlaceholderText("Describe what this workflow does...")
        self.workflow_desc.setMaximumHeight(80)
        self.workflow_desc.setStyleSheet(f"""
            QTextEdit {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 8px;
            }}
        """)
        info_layout.addRow("Description:", self.workflow_desc)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Add step buttons
        step_btns_layout = QHBoxLayout()
        step_btns_layout.setSpacing(8)
        
        add_action_btn = QPushButton("➕ Add Action")
        add_action_btn.setObjectName("success")
        add_action_btn.clicked.connect(self._add_action_step)
        step_btns_layout.addWidget(add_action_btn)
        
        add_condition_btn = QPushButton("🔀 Add Condition")
        add_condition_btn.setObjectName("primary")
        add_condition_btn.clicked.connect(self._add_condition_step)
        step_btns_layout.addWidget(add_condition_btn)
        
        add_loop_btn = QPushButton("🔄 Add Loop")
        add_loop_btn.setObjectName("primary")
        add_loop_btn.clicked.connect(self._add_loop_step)
        step_btns_layout.addWidget(add_loop_btn)
        
        add_wait_btn = QPushButton("⏱️ Add Wait")
        add_wait_btn.setObjectName("primary")
        add_wait_btn.clicked.connect(self._add_wait_step)
        step_btns_layout.addWidget(add_wait_btn)
        
        layout.addLayout(step_btns_layout)
        
        # Steps list
        steps_group = QGroupBox("Workflow Steps")
        steps_group.setStyleSheet(f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 16px;
                margin-top: 10px;
                font-weight: 600;
                color: {TEXT_PRIMARY};
            }}
        """)
        
        steps_layout = QVBoxLayout()
        
        self.steps_list = QListWidget()
        self.steps_list.setStyleSheet(f"""
            QListWidget {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 8px;
            }}
            QListWidget::item {{
                padding: 12px;
                border-bottom: 1px solid {BORDER};
            }}
            QListWidget::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
        """)
        steps_layout.addWidget(self.steps_list)
        
        # Step control buttons
        step_ctrl_layout = QHBoxLayout()
        
        edit_step_btn = QPushButton("✏️ Edit")
        edit_step_btn.clicked.connect(self._edit_step)
        step_ctrl_layout.addWidget(edit_step_btn)
        
        delete_step_btn = QPushButton("🗑️ Delete")
        delete_step_btn.setObjectName("danger")
        delete_step_btn.clicked.connect(self._delete_step)
        step_ctrl_layout.addWidget(delete_step_btn)
        
        move_up_btn = QPushButton("⬆️ Move Up")
        move_up_btn.clicked.connect(self._move_step_up)
        step_ctrl_layout.addWidget(move_up_btn)
        
        move_down_btn = QPushButton("⬇️ Move Down")
        move_down_btn.clicked.connect(self._move_step_down)
        step_ctrl_layout.addWidget(move_down_btn)
        
        steps_layout.addLayout(step_ctrl_layout)
        
        steps_group.setLayout(steps_layout)
        layout.addWidget(steps_group, 1)
        
        # Save/Load buttons
        action_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Save Workflow")
        save_btn.setObjectName("success")
        save_btn.clicked.connect(self._save_workflow)
        save_btn.setMinimumHeight(44)
        action_layout.addWidget(save_btn)
        
        load_btn = QPushButton("📂 Load Workflow")
        load_btn.setObjectName("primary")
        load_btn.clicked.connect(self._load_workflow)
        load_btn.setMinimumHeight(44)
        action_layout.addWidget(load_btn)
        
        clear_btn = QPushButton("🗑️ Clear All")
        clear_btn.setObjectName("danger")
        clear_btn.clicked.connect(self._clear_workflow)
        clear_btn.setMinimumHeight(44)
        action_layout.addWidget(clear_btn)
        
        layout.addLayout(action_layout)
    
    def _add_action_step(self):
        """Add an action step"""
        dialog = ActionStepDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            step = dialog.get_step_data()
            self.workflow_steps.append(step)
            self._refresh_steps_list()
    
    def _add_condition_step(self):
        """Add a condition step"""
        dialog = ConditionStepDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            step = dialog.get_step_data()
            self.workflow_steps.append(step)
            self._refresh_steps_list()
    
    def _add_loop_step(self):
        """Add a loop step"""
        dialog = LoopStepDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            step = dialog.get_step_data()
            self.workflow_steps.append(step)
            self._refresh_steps_list()
    
    def _add_wait_step(self):
        """Add a wait step"""
        step = {
            'type': 'wait',
            'duration': 2.0,
            'description': 'Wait for 2 seconds'
        }
        self.workflow_steps.append(step)
        self._refresh_steps_list()
    
    def _refresh_steps_list(self):
        """Refresh the steps list widget"""
        self.steps_list.clear()
        for i, step in enumerate(self.workflow_steps):
            step_type = step.get('type', 'unknown')
            desc = step.get('description', f"{step_type} step")
            item_text = f"[{i+1}] {step_type.upper()}: {desc}"
            self.steps_list.addItem(item_text)
    
    def _edit_step(self):
        """Edit selected step"""
        current_row = self.steps_list.currentRow()
        if current_row >= 0:
            # TODO: Implement edit dialog
            QMessageBox.information(self, "Edit Step", "Edit functionality coming soon!")
    
    def _delete_step(self):
        """Delete selected step"""
        current_row = self.steps_list.currentRow()
        if current_row >= 0:
            del self.workflow_steps[current_row]
            self._refresh_steps_list()
    
    def _move_step_up(self):
        """Move step up"""
        current_row = self.steps_list.currentRow()
        if current_row > 0:
            self.workflow_steps[current_row], self.workflow_steps[current_row-1] = \
                self.workflow_steps[current_row-1], self.workflow_steps[current_row]
            self._refresh_steps_list()
            self.steps_list.setCurrentRow(current_row - 1)
    
    def _move_step_down(self):
        """Move step down"""
        current_row = self.steps_list.currentRow()
        if current_row >= 0 and current_row < len(self.workflow_steps) - 1:
            self.workflow_steps[current_row], self.workflow_steps[current_row+1] = \
                self.workflow_steps[current_row+1], self.workflow_steps[current_row]
            self._refresh_steps_list()
            self.steps_list.setCurrentRow(current_row + 1)
    
    def _save_workflow(self):
        """Save workflow to file"""
        if not self.workflow_name.text():
            QMessageBox.warning(self, "Missing Name", "Please enter a workflow name.")
            return
        
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Workflow", "", "JSON Files (*.json)"
        )
        
        if filename:
            workflow_data = {
                'name': self.workflow_name.text(),
                'description': self.workflow_desc.toPlainText(),
                'steps': self.workflow_steps
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(workflow_data, f, indent=2)
            
            QMessageBox.information(self, "Saved", f"Workflow saved to:\n{filename}")
            self.workflow_saved.emit(filename)
    
    def _load_workflow(self):
        """Load workflow from file"""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Load Workflow", "", "JSON Files (*.json)"
        )
        
        if filename:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.workflow_name.setText(data.get('name', ''))
            self.workflow_desc.setPlainText(data.get('description', ''))
            self.workflow_steps = data.get('steps', [])
            self._refresh_steps_list()
            
            QMessageBox.information(self, "Loaded", f"Workflow loaded from:\n{filename}")
    
    def _clear_workflow(self):
        """Clear all steps"""
        reply = QMessageBox.question(
            self, "Clear Workflow",
            "Are you sure you want to clear all steps?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.workflow_steps.clear()
            self.workflow_name.clear()
            self.workflow_desc.clear()
            self._refresh_steps_list()


class ActionStepDialog(QDialog):
    """Dialog for adding/editing action steps"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Action Step")
        self.setMinimumWidth(500)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        
        self.action_type = QComboBox()
        self.action_type.addItems([
            "navigate", "click", "type", "select", "scroll",
            "screenshot", "javascript", "extract"
        ])
        form.addRow("Action Type:", self.action_type)
        
        self.selector = QLineEdit()
        self.selector.setPlaceholderText("#elementId or .className")
        form.addRow("Element Selector:", self.selector)
        
        self.value = QLineEdit()
        self.value.setPlaceholderText("Text to type or value")
        form.addRow("Value:", self.value)
        
        self.url = QLineEdit()
        self.url.setPlaceholderText("https://example.com")
        form.addRow("URL (for navigate):", self.url)
        
        self.description = QLineEdit()
        self.description.setPlaceholderText("What does this action do?")
        form.addRow("Description:", self.description)
        
        layout.addLayout(form)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_step_data(self):
        return {
            'type': 'action',
            'action': self.action_type.currentText(),
            'selector': self.selector.text(),
            'value': self.value.text(),
            'url': self.url.text(),
            'description': self.description.text() or f"{self.action_type.currentText()} action"
        }


class ConditionStepDialog(QDialog):
    """Dialog for adding condition steps"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Condition Step")
        self.setMinimumWidth(500)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        
        self.condition_type = QComboBox()
        self.condition_type.addItems([
            "element_exists", "text_contains", "variable_equals"
        ])
        form.addRow("Condition Type:", self.condition_type)
        
        self.selector = QLineEdit()
        self.selector.setPlaceholderText("#elementId or .className")
        form.addRow("Element Selector:", self.selector)
        
        self.check_value = QLineEdit()
        self.check_value.setPlaceholderText("Text or value to check")
        form.addRow("Check Value:", self.check_value)
        
        self.description = QLineEdit()
        self.description.setPlaceholderText("Describe this condition")
        form.addRow("Description:", self.description)
        
        layout.addLayout(form)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_step_data(self):
        return {
            'type': 'condition',
            'condition_type': self.condition_type.currentText(),
            'selector': self.selector.text(),
            'value': self.check_value.text(),
            'description': self.description.text() or f"{self.condition_type.currentText()} condition",
            'if_true': [],
            'if_false': []
        }


class LoopStepDialog(QDialog):
    """Dialog for adding loop steps"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Loop Step")
        self.setMinimumWidth(400)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        
        self.iterations = QSpinBox()
        self.iterations.setMinimum(1)
        self.iterations.setMaximum(1000)
        self.iterations.setValue(5)
        form.addRow("Iterations:", self.iterations)
        
        self.description = QLineEdit()
        self.description.setPlaceholderText("Describe this loop")
        form.addRow("Description:", self.description)
        
        layout.addLayout(form)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_step_data(self):
        return {
            'type': 'loop',
            'iterations': self.iterations.value(),
            'description': self.description.text() or f"Loop {self.iterations.value()} times",
            'actions': []
        }
