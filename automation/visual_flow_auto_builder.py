"""
Visual Flow Auto Builder - Automatically build visual flows from recordings
Integrates with FlowEditor to draw nodes and connections with animations
"""
from typing import List, Dict, Any
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtWidgets import QMessageBox
from pathlib import Path

from automation.flow_converter import FlowConverter


class AnimatedFlowBuilder(QObject):
    """Builds flow with smooth animations on canvas"""
    
    # Signals for progress tracking
    progress_updated = pyqtSignal(int, str)  # progress, message
    node_created = pyqtSignal(str)  # node_id
    connection_created = pyqtSignal(str, str)  # from_id, to_id
    build_completed = pyqtSignal()
    build_failed = pyqtSignal(str)  # error_message
    
    def __init__(self, flow_editor, parent=None):
        super().__init__(parent)
        self.flow_editor = flow_editor
        self.converter = FlowConverter()
        self.animation_delay = 300  # ms between node creation
        self.current_build_data = None
        self.node_map = {}  # Map flow node IDs to visual nodes
        
    def build_from_recording(self, recording_file: Path, animate: bool = True):
        """
        Build visual flow from recording file
        
        Args:
            recording_file: Path to recording JSON
            animate: Whether to animate the building process
        """
        try:
            # Convert recording to flow data
            self.progress_updated.emit(10, "📖 Loading recording...")
            flow_data = self.converter.convert_recording_to_flow(recording_file)
            
            if not flow_data['nodes']:
                self.build_failed.emit("No actions found in recording")
                return
            
            self.current_build_data = flow_data
            
            # Clear existing flow
            self.progress_updated.emit(20, "🧹 Clearing canvas...")
            self.flow_editor.clear_flow(confirm=False)
            
            if animate:
                # Build with animation
                self.progress_updated.emit(30, "🎨 Building flow...")
                self._build_animated()
            else:
                # Build instantly
                self._build_instant()
                self.build_completed.emit()
                
        except Exception as e:
            self.build_failed.emit(f"Failed to build flow: {str(e)}")
    
    def _build_instant(self):
        """Build flow instantly without animation"""
        nodes_data = self.current_build_data['nodes']
        connections_data = self.current_build_data['connections']
        
        # Create all nodes
        for i, node_data in enumerate(nodes_data):
            visual_node = self._create_visual_node(node_data)
            self.node_map[node_data['id']] = visual_node
            
            progress = 30 + int((i / len(nodes_data)) * 50)
            self.progress_updated.emit(progress, f"Creating nodes... ({i+1}/{len(nodes_data)})")
        
        # Create all connections
        for i, conn_data in enumerate(connections_data):
            self._create_visual_connection(conn_data)
            
            progress = 80 + int((i / len(connections_data)) * 20)
            self.progress_updated.emit(progress, f"Creating connections... ({i+1}/{len(connections_data)})")
        
        self.progress_updated.emit(100, "✅ Flow built successfully!")
    
    def _build_animated(self):
        """Build flow with smooth animations"""
        nodes_data = self.current_build_data['nodes']
        connections_data = self.current_build_data['connections']
        
        self.build_queue = []
        
        # Queue node creations
        for node_data in nodes_data:
            self.build_queue.append(('node', node_data))
        
        # Queue connection creations
        for conn_data in connections_data:
            self.build_queue.append(('connection', conn_data))
        
        # Start animated build
        self.build_index = 0
        self.total_items = len(self.build_queue)
        self._process_next_build_item()
    
    def _process_next_build_item(self):
        """Process next item in build queue"""
        if self.build_index >= len(self.build_queue):
            # Build complete
            self.progress_updated.emit(100, "✅ Flow built successfully!")
            self.build_completed.emit()
            return
        
        item_type, item_data = self.build_queue[self.build_index]
        
        # Calculate progress
        progress = 30 + int((self.build_index / self.total_items) * 70)
        
        if item_type == 'node':
            # Create node
            self.progress_updated.emit(progress, f"Creating node: {item_data['title']}")
            visual_node = self._create_visual_node(item_data)
            self.node_map[item_data['id']] = visual_node
            self.node_created.emit(item_data['id'])
            
            # Highlight newly created node
            visual_node.setSelected(True)
            
        elif item_type == 'connection':
            # Create connection
            from_id = item_data['from']
            to_id = item_data['to']
            self.progress_updated.emit(progress, f"Connecting nodes...")
            self._create_visual_connection(item_data)
            self.connection_created.emit(from_id, to_id)
        
        self.build_index += 1
        
        # Schedule next item with delay
        QTimer.singleShot(self.animation_delay, self._process_next_build_item)
    
    def _create_visual_node(self, node_data: Dict[str, Any]):
        """Create a visual node on the canvas"""
        node_type = node_data['type']
        title = node_data['title']
        x = node_data['x']
        y = node_data['y']
        params = node_data.get('params', {})
        
        # Create node using flow editor
        visual_node = self.flow_editor.add_node(node_type, title, x, y)
        
        # Set node parameters
        visual_node.params = params
        
        return visual_node
    
    def _create_visual_connection(self, conn_data: Dict[str, Any]):
        """Create a visual connection between nodes"""
        from_id = conn_data['from']
        to_id = conn_data['to']
        
        # Get visual nodes
        from_node = self.node_map.get(from_id)
        to_node = self.node_map.get(to_id)
        
        if from_node and to_node:
            # Import Connection class from visual_flow_editor
            from gui.visual_flow_editor import Connection
            
            # Create connection
            connection = Connection(from_node, to_node, is_from_output=True)
            self.flow_editor.scene.addItem(connection)
            self.flow_editor.connections.append(connection)
            
            return connection
        
        return None
    
    def set_animation_speed(self, speed: str):
        """
        Set animation speed
        
        Args:
            speed: 'slow' (500ms), 'normal' (300ms), 'fast' (100ms), 'instant' (0ms)
        """
        speed_map = {
            'slow': 500,
            'normal': 300,
            'fast': 100,
            'instant': 0
        }
        self.animation_delay = speed_map.get(speed, 300)


class RecordingToFlowIntegration:
    """Main integration class for recorder and flow editor"""
    
    def __init__(self, recorder_panel, flow_editor):
        self.recorder_panel = recorder_panel
        self.flow_editor = flow_editor
        self.auto_builder = AnimatedFlowBuilder(flow_editor)
        
        # Connect signals
        self._setup_connections()
    
    def _setup_connections(self):
        """Setup signal connections between components"""
        # When recording is saved, offer to auto-generate flow
        self.recorder_panel.recording_saved.connect(self._on_recording_saved)
        
        # Connect auto builder signals
        self.auto_builder.progress_updated.connect(self._on_build_progress)
        self.auto_builder.build_completed.connect(self._on_build_completed)
        self.auto_builder.build_failed.connect(self._on_build_failed)
    
    def _on_recording_saved(self, filepath: str):
        """Handle recording saved event - offer to auto-generate flow"""
        reply = QMessageBox.question(
            self.recorder_panel,
            "🎨 Auto-Generate Visual Flow?",
            "Recording saved successfully!\n\n"
            "Would you like to automatically generate a visual flow from this recording?\n\n"
            "This will:\n"
            "✨ Analyze your recorded actions\n"
            "🎯 Create optimized flow nodes\n"
            "🔗 Connect them intelligently\n"
            "📊 Display on Flow Editor canvas\n\n"
            "Generate flow now?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Switch to Flow Editor tab
            main_window = self.recorder_panel.window()
            if hasattr(main_window, 'main_tabs'):
                # Find Flow Editor tab
                for i in range(main_window.main_tabs.count()):
                    if 'Flow Editor' in main_window.main_tabs.tabText(i):
                        main_window.main_tabs.setCurrentIndex(i)
                        break
            
            # Start auto-build
            self.auto_generate_flow(filepath)
    
    def auto_generate_flow(self, recording_file: str, animate: bool = True):
        """
        Auto-generate visual flow from recording
        
        Args:
            recording_file: Path to recording JSON file
            animate: Whether to animate the building process
        """
        self.auto_builder.build_from_recording(Path(recording_file), animate)
    
    def _on_build_progress(self, progress: int, message: str):
        """Handle build progress updates"""
        # Update status bar or progress dialog
        if hasattr(self.flow_editor, 'window'):
            window = self.flow_editor.window()
            if hasattr(window, 'status'):
                window.status.showMessage(message)
    
    def _on_build_completed(self):
        """Handle build completion"""
        QMessageBox.information(
            self.flow_editor,
            "✅ Flow Generated Successfully!",
            "Visual flow has been automatically generated from your recording!\n\n"
            "You can now:\n"
            "• Edit nodes by double-clicking\n"
            "• Rearrange the layout\n"
            "• Add/remove connections\n"
            "• Save the flow for later use\n\n"
            "The flow is ready to execute!"
        )
    
    def _on_build_failed(self, error: str):
        """Handle build failure"""
        QMessageBox.critical(
            self.flow_editor,
            "❌ Flow Generation Failed",
            f"Failed to generate visual flow:\n\n{error}\n\n"
            "Please check the recording file and try again."
        )


class SmartFlowOptimizer:
    """Optimizes generated flows for better readability and performance"""
    
    @staticmethod
    def optimize_layout(nodes: List[Dict], connections: List[Dict]) -> List[Dict]:
        """Optimize node positions for better visual layout"""
        # Group nodes by category
        categories = {}
        for node in nodes:
            category = node.get('category', 'other')
            if category not in categories:
                categories[category] = []
            categories[category].append(node)
        
        # Arrange categories vertically
        y_offset = 100
        optimized_nodes = []
        
        for category, cat_nodes in categories.items():
            # Arrange nodes in this category horizontally
            x_offset = 100
            for node in cat_nodes:
                node['x'] = x_offset
                node['y'] = y_offset
                optimized_nodes.append(node)
                x_offset += 200
            
            y_offset += 150
        
        return optimized_nodes
    
    @staticmethod
    def merge_similar_actions(nodes: List[Dict]) -> List[Dict]:
        """Merge consecutive similar actions into loops"""
        if len(nodes) < 3:
            return nodes
        
        merged = []
        i = 0
        
        while i < len(nodes):
            node = nodes[i]
            
            # Look for similar consecutive nodes
            similar_count = 1
            j = i + 1
            
            while j < len(nodes) and SmartFlowOptimizer._are_similar(node, nodes[j]):
                similar_count += 1
                j += 1
            
            if similar_count >= 3:
                # Create a loop node
                loop_node = {
                    'id': node['id'],
                    'type': 'loop',
                    'title': f"🔄 Loop {similar_count}x: {node['title']}",
                    'x': node['x'],
                    'y': node['y'],
                    'params': {
                        'iterations': similar_count,
                        'action': node['type']
                    },
                    'category': 'control_flow'
                }
                merged.append(loop_node)
                i = j
            else:
                merged.append(node)
                i += 1
        
        return merged
    
    @staticmethod
    def _are_similar(node1: Dict, node2: Dict) -> bool:
        """Check if two nodes represent similar actions"""
        return (node1.get('type') == node2.get('type') and
                node1.get('category') == node2.get('category'))
    
    @staticmethod
    def add_error_handling(nodes: List[Dict], connections: List[Dict]) -> tuple:
        """Add error handling nodes at critical points"""
        enhanced_nodes = nodes.copy()
        enhanced_connections = connections.copy()
        
        # Find critical actions that might fail
        critical_types = ['click', 'type_text', 'open_url', 'get_value']
        
        for i, node in enumerate(nodes):
            if node.get('type') in critical_types:
                # Add a wait node before critical action
                wait_node = {
                    'id': f"wait_before_{node['id']}",
                    'type': 'wait_for_element',
                    'title': f"⏳ Wait for: {node['title']}",
                    'x': node['x'] - 100,
                    'y': node['y'] + 50,
                    'params': {'timeout': 10},
                    'category': 'wait'
                }
                enhanced_nodes.insert(i, wait_node)
                
                # Update connections
                # ... (connection logic)
        
        return enhanced_nodes, enhanced_connections


def create_flow_from_recording(recording_file: str, flow_editor, animate: bool = True) -> bool:
    """
    Convenience function to create flow from recording
    
    Args:
        recording_file: Path to recording JSON
        flow_editor: Visual flow editor instance
        animate: Whether to animate creation
    
    Returns:
        True if successful, False otherwise
    """
    try:
        builder = AnimatedFlowBuilder(flow_editor)
        builder.build_from_recording(Path(recording_file), animate)
        return True
    except Exception as e:
        print(f"❌ Failed to create flow: {e}")
        return False


if __name__ == "__main__":
    print("Visual Flow Auto Builder")
    print("This module provides automatic flow generation from recordings")
    print("Import and use with FlowEditor for best results")
