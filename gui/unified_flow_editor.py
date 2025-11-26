"""
Unified Flow Editor - Complete integration of Visual Flow + Workflow Builder features
"""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QFrame, QSplitter, QTextEdit, QGroupBox,
    QScrollArea, QTreeWidget, QTreeWidgetItem, QTabWidget,
    QCheckBox, QDialog, QDialogButtonBox, QMessageBox, QComboBox
)

from gui.visual_flow_editor import VisualFlowEditor, NodeType
from gui.styles import (
    PRIMARY, SUCCESS, DANGER, BG_DARK, BG_MEDIUM, CARD_BG,
    TEXT_PRIMARY, TEXT_SECONDARY, BORDER
)
import json


class UnifiedFlowEditor(QWidget):
    def _toggle_live_drawing(self, state):
        """Toggle live drawing mode from checkbox."""
        enabled = bool(state)
        # If you have a live drawing handler, call it here
        if hasattr(self, 'live_drawing_enabled'):
            self.live_drawing_enabled = enabled
        # Optionally, call backend or update UI as needed
        print(f"[UnifiedFlowEditor] Live drawing {'enabled' if enabled else 'disabled'}")
    """Enhanced visual flow editor with integrated properties panel and workflow preview"""
    
    flow_saved = pyqtSignal(str)
    workflow_saved = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Live computer monitor integration
        self.live_monitor = None
        self.is_live_monitoring = False
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialize the unified interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Add live monitoring controls at top
        live_controls = self._create_live_controls()
        layout.addWidget(live_controls)
        
        # Main splitter: Visual Editor (left) | Properties & Preview (right)
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left: Visual Flow Editor
        self.visual_editor = VisualFlowEditor(self)
        self.visual_editor.flow_saved.connect(self._on_flow_saved)
        main_splitter.addWidget(self.visual_editor)
        
        # Right: Properties and Workflow Preview Panel
        right_panel = self._create_right_panel()
        main_splitter.addWidget(right_panel)
        
        # Set splitter sizes (70% visual, 30% properties)
        main_splitter.setSizes([700, 300])
        main_splitter.setStretchFactor(0, 7)
        main_splitter.setStretchFactor(1, 3)
        
        layout.addWidget(main_splitter)
    
    def _create_right_panel(self):
        """Create right panel with tabs for properties and workflow preview"""
        panel = QWidget()
        panel.setMaximumWidth(400)
        panel.setStyleSheet(f"""
            QWidget {{
                background: {BG_MEDIUM};
                border-left: 2px solid {BORDER};
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Tab widget for different views
        tab_widget = QTabWidget()
        tab_widget.setStyleSheet(f"""
            QTabWidget::pane {{
                border: none;
                background: {BG_MEDIUM};
            }}
            QTabBar::tab {{
                background: {CARD_BG};
                color: {TEXT_SECONDARY};
                padding: 10px 20px;
                border: 1px solid {BORDER};
                border-bottom: none;
                font-weight: 600;
            }}
            QTabBar::tab:selected {{
                background: {PRIMARY};
                color: white;
            }}
            QTabBar::tab:hover:!selected {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
            }}
        """)
        
        # Tab 1: Flow Structure (tree view)
        structure_tab = self._create_structure_tab()
        tab_widget.addTab(structure_tab, "📊 Structure")
        
        # Tab 2: Workflow Preview (JSON/text)
        preview_tab = self._create_preview_tab()
        tab_widget.addTab(preview_tab, "📝 Preview")
        
        # Tab 3: Quick Actions
        actions_tab = self._create_actions_tab()
        tab_widget.addTab(actions_tab, "⚡ Actions")
        
        # Tab 4: Advanced Tools (from Workflow Builder)
        tools_tab = self._create_tools_tab()
        tab_widget.addTab(tools_tab, "🛠️ Tools")
        
        # Tab 5: App Tracking
        app_tracking_tab = self._create_app_tracking_tab()
        tab_widget.addTab(app_tracking_tab, "📱 Apps")
        
        layout.addWidget(tab_widget)
        
        return panel
    
    def _create_structure_tab(self):
        """Create flow structure tree view"""
        widget = QWidget()
        widget.setStyleSheet(f"background: {BG_DARK};")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # Title
        title = QLabel("📊 Flow Structure")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; padding: 8px;")
        layout.addWidget(title)
        
        # Tree widget
        self.structure_tree = QTreeWidget()
        self.structure_tree.setHeaderLabel("Nodes & Connections")
        self.structure_tree.setStyleSheet(f"""
            QTreeWidget {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 4px;
                font-size: 10pt;
            }}
            QTreeWidget::item {{
                padding: 6px;
                border-radius: 4px;
            }}
            QTreeWidget::item:selected {{
                background: {PRIMARY};
                color: white;
            }}
            QTreeWidget::item:hover {{
                background: {BG_MEDIUM};
            }}
        """)
        layout.addWidget(self.structure_tree)
        
        # Update button
        update_btn = QPushButton("🔄 Update Structure")
        update_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {SUCCESS};
            }}
        """)
        update_btn.clicked.connect(self._update_structure_tree)
        layout.addWidget(update_btn)
        
        return widget
    
    def _create_preview_tab(self):
        """Create workflow preview text area"""
        widget = QWidget()
        widget.setStyleSheet(f"background: {BG_DARK};")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # Title
        title = QLabel("� Workflow Preview")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; padding: 8px;")
        layout.addWidget(title)
        
        # Text preview
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setStyleSheet(f"""
            QTextEdit {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 8px;
                font-family: 'Courier New', monospace;
                font-size: 9pt;
            }}
        """)
        layout.addWidget(self.preview_text)
        
        # Update button
        update_btn = QPushButton("🔄 Generate Preview")
        update_btn.setStyleSheet(f"""
            QPushButton {{
                background: {PRIMARY};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {SUCCESS};
            }}
        """)
        update_btn.clicked.connect(self._update_workflow_preview)
        layout.addWidget(update_btn)
        
        return widget
    
    def _create_actions_tab(self):
        """Create quick actions panel"""
        widget = QWidget()
        widget.setStyleSheet(f"background: {BG_DARK};")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        
        # Title
        title = QLabel("⚡ Quick Actions")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; padding: 8px;")
        layout.addWidget(title)
        
        # Action buttons
        actions = [
            ("▶️ Run Flow", self._run_flow, SUCCESS),
            ("💾 Save Flow", lambda: self.visual_editor.save_flow(), PRIMARY),
            ("📂 Load Flow", lambda: self.visual_editor.load_flow(), PRIMARY),
            ("📤 Export Workflow", lambda: self.visual_editor.export_to_workflow(), PRIMARY),
            ("🗑️ Clear All", lambda: self.visual_editor.clear_flow(), DANGER),
            ("✅ Validate Flow", self._validate_flow, SUCCESS),
        ]
        
        for text, callback, color in actions:
            btn = QPushButton(text)
            btn.setMinimumHeight(40)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {color};
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 10px;
                    font-weight: 600;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background: {SUCCESS if color != DANGER else '#DC2626'};
                }}
            """)
            btn.clicked.connect(callback)
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # Info box
        info = QLabel(
            "💡 Tips:\n"
            "• Visual + Text combined\n"
            "• See structure in real-time\n"
            "• Preview workflow JSON\n"
            "• Validate before running"
        )
        info.setStyleSheet(f"""
            color: {TEXT_SECONDARY};
            font-size: 9pt;
            padding: 12px;
            background: {CARD_BG};
            border-radius: 6px;
            border: 1px solid {BORDER};
        """)
        info.setWordWrap(True)
        layout.addWidget(info)
        
        return widget
    
    def _update_structure_tree(self):
        """Update the structure tree with current flow"""
        self.structure_tree.clear()
        
        if not hasattr(self.visual_editor, 'nodes'):
            return
        
        # Add nodes
        for i, node in enumerate(self.visual_editor.nodes):
            node_item = QTreeWidgetItem([f"Node {i+1}: {node.title}"])
            node_item.setIcon(0, self.style().standardIcon(self.style().StandardPixmap.SP_FileIcon))
            
            # Add node type
            type_item = QTreeWidgetItem([f"Type: {node.node_type}"])
            node_item.addChild(type_item)
            
            # Add parameters
            if node.params:
                params_item = QTreeWidgetItem(["Parameters:"])
                for key, value in node.params.items():
                    param_item = QTreeWidgetItem([f"{key}: {value}"])
                    params_item.addChild(param_item)
                node_item.addChild(params_item)
            
            # Add connections
            outgoing = [c for c in node.connections if c.start_node == node]
            if outgoing:
                conn_item = QTreeWidgetItem([f"Connections: {len(outgoing)}"])
                for conn in outgoing:
                    end_idx = self.visual_editor.nodes.index(conn.end_node)
                    conn_detail = QTreeWidgetItem([f"→ Node {end_idx+1}: {conn.end_node.title}"])
                    conn_item.addChild(conn_detail)
                node_item.addChild(conn_item)
            
            self.structure_tree.addTopLevelItem(node_item)
        
        self.structure_tree.expandAll()
    
    def _update_workflow_preview(self):
        """Update workflow preview text"""
        if not hasattr(self.visual_editor, 'nodes'):
            return
        
        # Generate workflow structure
        workflow = {
            'name': 'Visual Flow Workflow',
            'description': 'Generated from visual flow editor',
            'nodes': [],
            'connections': []
        }
        
        # Add nodes
        for i, node in enumerate(self.visual_editor.nodes):
            workflow['nodes'].append({
                'id': i,
                'type': node.node_type,
                'title': node.title,
                'params': node.params,
                'position': {'x': node.pos().x(), 'y': node.pos().y()}
            })
        
        # Add connections
        seen = set()
        for node in self.visual_editor.nodes:
            for conn in node.connections:
                if conn.start_node == node:
                    conn_id = (id(conn.start_node), id(conn.end_node))
                    if conn_id not in seen:
                        seen.add(conn_id)
                        workflow['connections'].append({
                            'from': self.visual_editor.nodes.index(conn.start_node),
                            'to': self.visual_editor.nodes.index(conn.end_node)
                        })
        
        # Display as formatted JSON
        self.preview_text.setPlainText(json.dumps(workflow, indent=2, ensure_ascii=False))
    
    def _validate_flow(self):
        """Validate the flow structure"""
        from PyQt6.QtWidgets import QMessageBox
        
        if not hasattr(self.visual_editor, 'nodes') or len(self.visual_editor.nodes) == 0:
            QMessageBox.warning(self, "Validation", "Flow is empty!")
            return
        
        issues = []
        
        # 🆕 Start node is optional now (can start from any node)
        # Check for start node
        # has_start = any(node.node_type == "start" for node in self.visual_editor.nodes)
        # if not has_start:
        #     issues.append("❌ Missing START node")
        
        # Check for terminate node
        has_terminate = any(node.node_type == "terminate" for node in self.visual_editor.nodes)
        if not has_terminate:
            issues.append("⚠️ No TERMINATE node (flow may run indefinitely)")
        
        # Check for disconnected nodes (skip start node check)
        for i, node in enumerate(self.visual_editor.nodes):
            if not any(c.end_node == node for n in self.visual_editor.nodes for c in n.connections):
                # Node has no incoming connections
                if not any(c.start_node == node for c in node.connections):
                    # Also has no outgoing connections - completely isolated
                    issues.append(f"⚠️ Node {i+1} ({node.title}) is isolated (no connections)")
        
        # Check for nodes without parameters
        for i, node in enumerate(self.visual_editor.nodes):
            if node.node_type in ["open_url", "click", "type_text"] and not node.params:
                issues.append(f"❌ Node {i+1} ({node.title}) missing required parameters")
        
        if issues:
            QMessageBox.warning(self, "Validation Issues", "\n".join(issues))
        else:
            QMessageBox.information(self, "Validation", "✅ Flow is valid!")
    
    def _run_flow(self):
        """Run the current flow"""
        QMessageBox.information(
            self, 
            "Run Flow", 
            "Flow execution will be implemented.\nUse 'Export to Workflow' to generate executable workflow."
        )
    
    def _create_tools_tab(self):
        """Create advanced tools panel with batch operations and utilities"""
        widget = QWidget()
        widget.setStyleSheet(f"background: {BG_DARK};")
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        
        # Title
        title = QLabel("🛠️ Advanced Tools")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; padding: 8px;")
        layout.addWidget(title)
        
        # === Node Operations ===
        node_ops = QGroupBox("Node Operations")
        node_ops.setStyleSheet(self._group_style())
        node_ops_layout = QVBoxLayout()
        
        # Batch add nodes
        batch_add_btn = self._create_tool_button(
            "➕ Batch Add Nodes", 
            "Add multiple nodes at once"
        )
        batch_add_btn.clicked.connect(self._batch_add_nodes)
        node_ops_layout.addWidget(batch_add_btn)
        
        # Duplicate selected
        duplicate_btn = self._create_tool_button(
            "📋 Duplicate Selected",
            "Copy selected nodes"
        )
        duplicate_btn.clicked.connect(self._duplicate_nodes)
        node_ops_layout.addWidget(duplicate_btn)
        
        # Align nodes
        align_btn = self._create_tool_button(
            "↔️ Align Nodes",
            "Align horizontally/vertically"
        )
        align_btn.clicked.connect(self._align_nodes)
        node_ops_layout.addWidget(align_btn)
        
        # Distribute nodes
        distribute_btn = self._create_tool_button(
            "⚖️ Distribute Evenly",
            "Space nodes evenly"
        )
        distribute_btn.clicked.connect(self._distribute_nodes)
        node_ops_layout.addWidget(distribute_btn)
        
        node_ops.setLayout(node_ops_layout)
        layout.addWidget(node_ops)
        
        # === Connection Tools ===
        conn_tools = QGroupBox("Connection Tools")
        conn_tools.setStyleSheet(self._group_style())
        conn_tools_layout = QVBoxLayout()
        
        # Auto-connect sequential
        auto_connect_btn = self._create_tool_button(
            "🔗 Auto-Connect Sequential",
            "Connect nodes in order"
        )
        auto_connect_btn.clicked.connect(self._auto_connect_sequential)
        conn_tools_layout.addWidget(auto_connect_btn)
        
        # Remove all connections
        remove_conn_btn = self._create_tool_button(
            "✂️ Remove All Connections",
            "Clear all connections"
        )
        remove_conn_btn.clicked.connect(self._remove_all_connections)
        conn_tools_layout.addWidget(remove_conn_btn)
        
        # Show connection stats
        conn_stats_btn = self._create_tool_button(
            "📈 Connection Statistics",
            "View connection info"
        )
        conn_stats_btn.clicked.connect(self._show_connection_stats)
        conn_tools_layout.addWidget(conn_stats_btn)
        
        conn_tools.setLayout(conn_tools_layout)
        layout.addWidget(conn_tools)
        
        # === Workflow Templates ===
        templates = QGroupBox("Workflow Templates")
        templates.setStyleSheet(self._group_style())
        templates_layout = QVBoxLayout()
        
        # Load template
        template_combo = QComboBox()
        template_combo.addItems([
            "Select Template...",
            "🌐 Web Scraping Flow",
            "🔐 Login & Navigate",
            "📊 Data Collection",
            "🔄 Batch Processing",
            "🧪 API Testing"
        ])
        template_combo.setStyleSheet(f"""
            QComboBox {{
                background: {CARD_BG};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 8px;
            }}
            QComboBox:hover {{
                border-color: {PRIMARY};
            }}
        """)
        templates_layout.addWidget(template_combo)
        
        load_template_btn = self._create_tool_button(
            "📥 Load Template",
            "Apply selected template"
        )
        load_template_btn.clicked.connect(lambda: self._load_template(template_combo.currentText()))
        templates_layout.addWidget(load_template_btn)
        
        templates.setLayout(templates_layout)
        layout.addWidget(templates)
        
        # === Import/Export ===
        import_export = QGroupBox("Import/Export")
        import_export.setStyleSheet(self._group_style())
        ie_layout = QVBoxLayout()
        
        # Import from JSON
        import_btn = self._create_tool_button(
            "📥 Import JSON Workflow",
            "Import from workflow file"
        )
        import_btn.clicked.connect(self._import_json_workflow)
        ie_layout.addWidget(import_btn)
        
        # Export to Python
        export_py_btn = self._create_tool_button(
            "🐍 Export as Python Script",
            "Generate Python code"
        )
        export_py_btn.clicked.connect(self._export_as_python)
        ie_layout.addWidget(export_py_btn)
        
        # Export to Markdown
        export_md_btn = self._create_tool_button(
            "📝 Export Documentation",
            "Generate Markdown docs"
        )
        export_md_btn.clicked.connect(self._export_as_markdown)
        ie_layout.addWidget(export_md_btn)
        
        import_export.setLayout(ie_layout)
        layout.addWidget(import_export)
        
        # === Variables & Data ===
        variables = QGroupBox("Variables & Data")
        variables.setStyleSheet(self._group_style())
        var_layout = QVBoxLayout()
        
        # Manage variables
        manage_vars_btn = self._create_tool_button(
            "📦 Manage Variables",
            "Create/edit workflow variables"
        )
        manage_vars_btn.clicked.connect(self._manage_variables)
        var_layout.addWidget(manage_vars_btn)
        
        # Import test data
        import_data_btn = self._create_tool_button(
            "📊 Import Test Data",
            "Load CSV/JSON data"
        )
        import_data_btn.clicked.connect(self._import_test_data)
        var_layout.addWidget(import_data_btn)
        
        variables.setLayout(var_layout)
        layout.addWidget(variables)
        
        layout.addStretch()
        
        scroll.setWidget(content)
        
        main_layout = QVBoxLayout(widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        
        return widget
    
    def _group_style(self):
        """Return consistent group box style"""
        return f"""
            QGroupBox {{
                background: {CARD_BG};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 16px;
                margin-top: 10px;
                font-weight: 600;
                color: {TEXT_PRIMARY};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
        """
    
    def _create_tool_button(self, text, tooltip):
        """Create a styled tool button"""
        btn = QPushButton(text)
        btn.setToolTip(tooltip)
        btn.setMinimumHeight(36)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 6px;
                padding: 8px 12px;
                text-align: left;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {PRIMARY};
                color: white;
                border-color: {PRIMARY};
            }}
        """)
        return btn
    
    # === Tool Implementations ===
    
    def _batch_add_nodes(self):
        """Batch add multiple nodes"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Batch Add Nodes")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout(dialog)
        
        QLabel("Select node types to add:").setStyleSheet(f"color: {TEXT_PRIMARY}; font-weight: 600;")
        layout.addWidget(QLabel("Select node types to add:"))
        
        # Checkboxes for node types
        node_types = [
            ("🌐 Open URL", NodeType.OPEN_URL),
            ("👆 Click", NodeType.CLICK),
            ("⌨️ Type Text", NodeType.TYPE_TEXT),
            ("⏱️ Sleep", NodeType.SLEEP),
            ("📜 Scroll", NodeType.SCROLL),
            ("📸 Screenshot", NodeType.SCREENSHOT),
        ]
        
        checkboxes = []
        for label, node_type in node_types:
            cb = QCheckBox(label)
            cb.setProperty('node_type', node_type)
            checkboxes.append(cb)
            layout.addWidget(cb)
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            x, y = 0, 0
            for cb in checkboxes:
                if cb.isChecked():
                    node_type = cb.property('node_type')
                    self.visual_editor.add_node(node_type, cb.text().split()[1], x, y)
                    x += 150
                    if x > 600:
                        x = 0
                        y += 100
    
    def _duplicate_nodes(self):
        """Duplicate selected nodes"""
        selected = [item for item in self.visual_editor.scene.selectedItems() 
                   if hasattr(item, 'node_type') and hasattr(item, 'title') and hasattr(item, 'params')]
        if not selected:
            QMessageBox.information(self, "Duplicate", "No nodes selected!")
            return
        
        for node in selected:
            node_type = getattr(node, 'node_type', None)
            title = getattr(node, 'title', None)
            params = getattr(node, 'params', None)
            if node_type is None or title is None or params is None:
                continue
            new_node = self.visual_editor.add_node(
                node_type,
                title,
                node.pos().x() + 150,
                node.pos().y() + 50
            )
            new_node.params = params.copy()
        
        QMessageBox.information(self, "Success", f"Duplicated {len(selected)} node(s)")
    
    def _align_nodes(self):
        """Align selected nodes"""
        selected = [item for item in self.visual_editor.scene.selectedItems() 
                   if hasattr(item, 'node_type') and hasattr(item, 'title') and hasattr(item, 'params')]
        if len(selected) < 2:
            QMessageBox.information(self, "Align", "Select at least 2 nodes!")
            return
        
        # Align to average Y position
        avg_y = sum(node.pos().y() for node in selected) / len(selected)
        for node in selected:
            node.setPos(node.pos().x(), avg_y)
        
        QMessageBox.information(self, "Success", f"Aligned {len(selected)} nodes horizontally")
    
    def _distribute_nodes(self):
        """Distribute nodes evenly"""
        selected = sorted(
            [item for item in self.visual_editor.scene.selectedItems() if hasattr(item, 'node_type')],
            key=lambda n: n.pos().x()
        )
        if len(selected) < 3:
            QMessageBox.information(self, "Distribute", "Select at least 3 nodes!")
            return
        
        start_x = selected[0].pos().x()
        end_x = selected[-1].pos().x()
        spacing = (end_x - start_x) / (len(selected) - 1)
        
        for i, node in enumerate(selected):
            node.setPos(start_x + i * spacing, node.pos().y())
        
        QMessageBox.information(self, "Success", f"Distributed {len(selected)} nodes evenly")
    
    def _auto_connect_sequential(self):
        """Auto-connect nodes in sequence"""
        from gui.visual_flow_editor import Connection
        
        nodes = sorted(self.visual_editor.nodes, key=lambda n: (n.pos().y(), n.pos().x()))
        if len(nodes) < 2:
            QMessageBox.information(self, "Auto-Connect", "Need at least 2 nodes!")
            return
        
        for i in range(len(nodes) - 1):
            connection = Connection(nodes[i], nodes[i+1])
            self.visual_editor.scene.addItem(connection)
            self.visual_editor.connections.append(connection)
        
        QMessageBox.information(self, "Success", f"Created {len(nodes)-1} connections")
    
    def _remove_all_connections(self):
        """Remove all connections"""
        reply = QMessageBox.question(
            self, "Confirm",
            "Remove all connections?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            for conn in self.visual_editor.connections[:]:
                conn.remove()
            self.visual_editor.connections.clear()
            QMessageBox.information(self, "Success", "All connections removed")
    
    def _show_connection_stats(self):
        """Show connection statistics"""
        total = len(self.visual_editor.connections)
        nodes_with_in = len([n for n in self.visual_editor.nodes 
                            if any(c.end_node == n for c in self.visual_editor.connections)])
        nodes_with_out = len([n for n in self.visual_editor.nodes 
                             if any(c.start_node == n for c in self.visual_editor.connections)])
        
        stats = f"""
Connection Statistics:
━━━━━━━━━━━━━━━━━━
Total Connections: {total}
Nodes with Input: {nodes_with_in}
Nodes with Output: {nodes_with_out}
Total Nodes: {len(self.visual_editor.nodes)}
        """
        QMessageBox.information(self, "Statistics", stats.strip())
    
    def _load_template(self, template_name):
        """Load a workflow template"""
        if template_name == "Select Template...":
            return
        
        QMessageBox.information(
            self, "Template",
            f"Loading template: {template_name}\n(Templates will be implemented)"
        )
    
    def _import_json_workflow(self):
        """Import workflow from JSON"""
        QMessageBox.information(
            self, "Import",
            "Import JSON workflow feature will be implemented"
        )
    
    def _export_as_python(self):
        """Export flow as Python script"""
        QMessageBox.information(
            self, "Export",
            "Export to Python feature will be implemented"
        )
    
    def _export_as_markdown(self):
        """Export flow documentation as Markdown"""
        QMessageBox.information(
            self, "Export",
            "Export documentation feature will be implemented"
        )
    
    def _manage_variables(self):
        """Manage workflow variables"""
        QMessageBox.information(
            self, "Variables",
            "Variable management feature will be implemented"
        )
    
    def _import_test_data(self):
        """Import test data from file"""
        QMessageBox.information(
            self, "Import Data",
            "Import test data feature will be implemented"
        )
    
    def _on_flow_saved(self, filename: str):
        """Handle flow saved event"""
        self.flow_saved.emit(filename)
        self.workflow_saved.emit(filename)
    
    # ========== LIVE COMPUTER MONITORING ==========
    
    def _create_live_controls(self):
        """Create live monitoring control panel"""
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a1a2e, stop:1 #16213e);
                border-bottom: 2px solid {PRIMARY};
                padding: 8px;
            }}
        """)
        
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(12, 8, 12, 8)
        
        # Title
        title = QLabel("🎬 Live Computer Activity Monitor")
        title.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {PRIMARY}; padding: 4px;")
        layout.addWidget(title)
        
        layout.addStretch()
        
        # Activity counter
        self.activity_counter = QLabel("0 activities")
        self.activity_counter.setStyleSheet(f"""
            color: {TEXT_SECONDARY};
            background: {BG_DARK};
            padding: 6px 12px;
            border-radius: 4px;
            font-size: 10pt;
        """)
        layout.addWidget(self.activity_counter)
        
        # Live drawing checkbox
        self.live_drawing_checkbox = QCheckBox("Show User Actions")
        self.live_drawing_checkbox.setChecked(True)
        self.live_drawing_checkbox.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 10pt; margin-left: 10px;")
        self.live_drawing_checkbox.stateChanged.connect(self._toggle_live_drawing)
        layout.addWidget(self.live_drawing_checkbox)
        
        # Start button
        self.start_monitor_btn = QPushButton("▶️ START MONITORING")
        self.start_monitor_btn.setStyleSheet(f"""
            QPushButton {{
                background: {SUCCESS};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: #27ae60;
            }}
            QPushButton:pressed {{
                background: #229954;
            }}
        """)
        self.start_monitor_btn.clicked.connect(self._start_live_monitoring)
        layout.addWidget(self.start_monitor_btn)
        
        # Stop button
        self.stop_monitor_btn = QPushButton("⏹️ STOP MONITORING")
        self.stop_monitor_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DANGER};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: #c0392b;
            }}
            QPushButton:pressed {{
                background: #a93226;
            }}
        """)
        self.stop_monitor_btn.clicked.connect(self._stop_live_monitoring)
        self.stop_monitor_btn.setEnabled(False)
        layout.addWidget(self.stop_monitor_btn)
        
        # Clear button
        clear_btn = QPushButton("🗑️ CLEAR")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: {BG_DARK};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER};
                padding: 10px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 10pt;
            }}
            QPushButton:hover {{
                background: {BG_MEDIUM};
                border-color: {PRIMARY};
            }}
        """)
        clear_btn.clicked.connect(self._clear_activities)
        layout.addWidget(clear_btn)
        
        return panel
    
    def _start_live_monitoring(self):
        """Start live computer activity monitoring with real-time canvas updates"""
        try:
            print("🎬 START MONITORING button clicked")
            # Check for required dependencies (pygetwindow check removed as it is not used)
            # Import here to avoid circular dependency
            from automation.live_flow_integration import LiveFlowIntegration
            print(f"📋 Visual editor reference: {self.visual_editor}")
            # Create integration with visual editor
            self.live_monitor = LiveFlowIntegration(self.visual_editor)
            print(f"✅ Live monitor created: {self.live_monitor}")
            # Connect signals for UI updates
            self.live_monitor.activity_added.connect(self._on_live_activity)
            self.live_monitor.node_created.connect(self._on_live_node_created)
            self.live_monitor.stats_updated.connect(self._on_live_stats_updated)
            # Start recording (this will start monitoring and create file)
            session_id = self.live_monitor.start_recording()
            print(f"✅ Recording started - Session: {session_id}")
            # Update UI
            self.is_live_monitoring = True
            self.start_monitor_btn.setEnabled(False)
            self.stop_monitor_btn.setEnabled(True)
            # Update counter periodically
            from PyQt6.QtCore import QTimer
            self.activity_timer = QTimer()
            self.activity_timer.timeout.connect(self._update_activity_counter)
            self.activity_timer.start(1000)  # Update every second
            print("✅ Activity timer started")
            QMessageBox.information(
                self,
                "✅ Monitoring Started",
                "Live computer activity monitoring started!\n\n"
                "All your keyboard, mouse, and window activities\n"
                "will appear as NODES in the Flow Editor canvas.\n\n"
                "💡 You can:\n"
                "• Double-click node to edit\n"
                "• Drag to reposition\n"
                "• Right-click drag to connect\n"
                "• Delete key to remove\n"
                "• View real-time updates!"
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Error",
                f"Failed to start monitoring:\n{e}"
            )
            print(f"❌ Error starting monitoring: {e}")
            import traceback
            traceback.print_exc()
    
    def _stop_live_monitoring(self):
        """Stop live monitoring"""
        try:
            if self.live_monitor:
                # Stop recording (this will get stats and save file)
                stats = self.live_monitor.stop_recording()

                # Update UI
                self.is_live_monitoring = False
                self.start_monitor_btn.setEnabled(True)
                self.stop_monitor_btn.setEnabled(False)

                # Stop timer
                if hasattr(self, 'activity_timer'):
                    self.activity_timer.stop()

                # Get saved file path
                filepath = self.live_monitor.get_recording_file_path()

                # Auto-load/render nodes from saved JSON file
                if filepath:
                    try:
                        self.visual_editor.clear_flow(confirm=False)
                        with open(filepath, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        # Load nodes
                        for node_data in data.get('nodes', []):
                            node = self.visual_editor.add_node(
                                node_data.get('type', 'ACTION'),
                                node_data.get('title', ''),
                                node_data.get('x', 100),
                                node_data.get('y', 100)
                            )
                            node.params = node_data.get('params', {})
                        # Load connections
                        for conn_data in data.get('connections', []):
                            start_node = self.visual_editor.nodes[conn_data['from']]
                            end_node = self.visual_editor.nodes[conn_data['to']]
                            from gui.visual_flow_editor import Connection
                            connection = Connection(start_node, end_node)
                            self.visual_editor.scene.addItem(connection)
                            self.visual_editor.connections.append(connection)
                        print(f"✅ Auto-loaded {len(data.get('nodes', []))} nodes from {filepath}")
                    except Exception as e:
                        print(f"❌ Error auto-loading nodes: {e}")

                # Show summary with file info
                QMessageBox.information(
                    self,
                    "⏹️ Monitoring Stopped",
                    f"Live monitoring stopped and saved!\n\n"
                    f"📁 Saved to:\n{filepath}\n\n"
                    f"📊 Statistics:\n"
                    f"• Total Nodes Created: {stats.get('total_nodes', 0)}\n"
                    f"• Keyboard Events: {stats.get('keyboard_events', 0)}\n"
                    f"• Mouse Events: {stats.get('mouse_events', 0)}\n"
                    f"• Window Changes: {stats.get('window_changes', 0)}\n\n"
                    f"💡 All nodes are now on canvas - you can edit them!\n"
                    f"💾 Flow saved to JSON file for replay!"
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Error",
                f"Failed to stop monitoring:\n{e}"
            )
            print(f"❌ Error stopping monitoring: {e}")
            import traceback
            traceback.print_exc()
    
    def _clear_activities(self):
        """Clear all activity nodes"""
        reply = QMessageBox.question(
            self,
            "Clear Activities",
            "Are you sure you want to clear all activity nodes?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.live_monitor:
                self.live_monitor.clear_activities()
            
            # Also clear the canvas using clear_flow method
            if hasattr(self.visual_editor, 'clear_flow'):
                self.visual_editor.clear_flow(confirm=False)
            
            self.activity_counter.setText("0 nodes | 0 activities")
    
    def _update_activity_counter(self):
        """Update activity counter display"""
        if self.live_monitor:
            stats = getattr(self.live_monitor.monitor, 'stats', {})
            total = stats.get('total_activities', 0)
            nodes = len(self.live_monitor.recorded_activities)
            self.activity_counter.setText(f"{nodes} nodes | {total} activities")
    
    def _on_live_activity(self, activity_type: str, data: dict):
        """Handle new live activity"""
        # This is called when a new activity is detected
        # The node has already been created by LiveFlowIntegration
        print(f"🎬 New activity: {activity_type}")
    
    def _on_live_node_created(self, node):
        """Handle new node created from live activity"""
        # Node was just added to canvas
        # You could add visual effects here (e.g., flash animation)
        print(f"✨ New node created: {node.title}")
        
        # Update app tracking panel if available
        if hasattr(self, 'app_tracking_panel') and hasattr(node, 'params'):
            # Extract app from node params
            window = node.params.get('window', {})
            if isinstance(window, dict):
                app = window.get('app', window.get('title', ''))
                if app:
                    self.app_tracking_panel.add_app_activity(app, node)
    
    def _on_live_stats_updated(self, stats: dict):
        """Handle stats update"""
        # Could update a stats panel if you add one
        pass
    
    def _create_app_tracking_tab(self):
        """Create app tracking tab"""
        from gui.app_tracking_panel import AppTrackingPanel
        
        self.app_tracking_panel = AppTrackingPanel()
        self.app_tracking_panel.app_selected.connect(self._on_app_selected)
        
        return self.app_tracking_panel
    
    def _on_app_selected(self, app_name: str):
        """Handle app selection - highlight relevant nodes"""
        if not self.live_monitor:
            return
        
        # Get nodes for this app
        app_nodes = self.live_monitor.app_nodes.get(app_name, [])
        
        # Clear current selection
        for item in self.visual_editor.scene.selectedItems():
            item.setSelected(False)
        
        # Select app nodes
        for node in app_nodes:
            node.setSelected(True)
        
        print(f"📱 Highlighted {len(app_nodes)} nodes for app: {app_name}")

