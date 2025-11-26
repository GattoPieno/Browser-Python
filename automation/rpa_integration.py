"""
RPA Integration Module - Connects Recorder, Converter, and Flow Editor
This module provides the main integration point for the complete RPA system
"""
from pathlib import Path
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import QObject

from automation.visual_flow_auto_builder import AnimatedFlowBuilder


class RPASystemIntegration(QObject):
    """
    Main integration class for the complete RPA system
    
    Connects:
    - Recorder Panel (captures user actions)
    - Flow Converter (analyzes and converts actions)
    - Visual Flow Editor (displays and edits flows)
    - Animated Builder (creates flows with animations)
    
    Usage:
        # In main_window.py initialization:
        from automation.rpa_integration import RPASystemIntegration
        
        self.rpa_integration = RPASystemIntegration(
            recorder_panel=self.recorder_panel,
            flow_editor=self.visual_flow_editor
        )
        
        # That's it! The integration is automatic.
    """
    
    def __init__(self, recorder_panel, flow_editor, parent=None, enable_realtime=True):
        super().__init__(parent)
        self.recorder_panel = recorder_panel
        self.flow_editor = flow_editor
        self.enable_realtime = enable_realtime
        
        # Create animated builder
        self.auto_builder = AnimatedFlowBuilder(flow_editor)
        
        # Real-time tracking
        self.realtime_mode = False
        self.current_flow_nodes = []
        self.current_flow_connections = []
        self.node_counter = 0
        
        # Setup connections
        self._setup_connections()
        
        print("🎯 RPA System Integration initialized successfully!")
        print("   ✅ Recorder Panel connected")
        print("   ✅ Flow Editor connected")
        print("   ✅ Auto Builder ready")
        if enable_realtime:
            print("   ✅ Real-time conversion ENABLED")
    
    def _setup_connections(self):
        """Setup all signal/slot connections"""
        
        # Override recorder's convert method
        self.recorder_panel._convert_recording_to_flow = self._handle_convert_to_flow
        
        # Connect auto builder signals to UI
        self.auto_builder.progress_updated.connect(self._on_build_progress)
        self.auto_builder.build_completed.connect(self._on_build_completed)
        self.auto_builder.build_failed.connect(self._on_build_failed)
        self.auto_builder.node_created.connect(self._on_node_created)
        self.auto_builder.connection_created.connect(self._on_connection_created)
        
        # Connect to recorder signals for real-time mode
        if self.enable_realtime:
            self.recorder_panel.recording_started.connect(self._on_recording_started)
            self.recorder_panel.recording_stopped.connect(self._on_recording_stopped)
            
            # Hook into add_action to capture actions in real-time
            self._original_add_action = self.recorder_panel.add_action
            self.recorder_panel.add_action = self._add_action_with_realtime
    
    def _handle_convert_to_flow(self, recording_file: str):
        """
        Handle recording to flow conversion
        
        This method is called when user clicks "Convert to Flow" button
        in the recorder panel.
        """
        print(f"🎨 Converting recording to flow: {recording_file}")
        
        # Switch to Flow Editor tab
        self._switch_to_flow_editor_tab()
        
        # Ask for animation preference
        reply = QMessageBox.question(
            self.recorder_panel,
            "🎬 Animation Style",
            "How would you like to build the flow?\n\n"
            "🎬 Animated: Watch nodes appear one by one (recommended)\n"
            "⚡ Instant: Create all nodes immediately\n\n"
            "Choose animation style:",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        
        animate = (reply == QMessageBox.StandardButton.Yes)
        
        # Set animation speed based on user preference
        if animate:
            self.auto_builder.set_animation_speed('normal')  # 300ms delay
        else:
            self.auto_builder.set_animation_speed('instant')  # 0ms delay
        
        # Start conversion
        try:
            self.auto_builder.build_from_recording(Path(recording_file), animate)
        except Exception as e:
            QMessageBox.critical(
                self.recorder_panel,
                "❌ Conversion Failed",
                f"Failed to convert recording to flow:\n\n{str(e)}\n\n"
                "Please check the recording file and try again."
            )
    
    def _switch_to_flow_editor_tab(self):
        """Switch to Flow Editor tab if it exists"""
        try:
            main_window = self.recorder_panel.window()
            if hasattr(main_window, 'main_tabs'):
                # Find Flow Editor tab by searching for its name
                for i in range(main_window.main_tabs.count()):
                    tab_text = main_window.main_tabs.tabText(i)
                    if 'Flow Editor' in tab_text or 'Visual Flow' in tab_text:
                        main_window.main_tabs.setCurrentIndex(i)
                        print(f"✅ Switched to Flow Editor tab (index {i})")
                        return
                print("⚠️ Flow Editor tab not found")
        except Exception as e:
            print(f"⚠️ Could not switch tabs: {e}")
    
    def _on_build_progress(self, progress: int, message: str):
        """Handle build progress updates"""
        # Update status bar
        try:
            main_window = self.recorder_panel.window()
            if hasattr(main_window, 'status'):
                main_window.status.showMessage(f"{message} ({progress}%)")
            print(f"📊 Progress: {progress}% - {message}")
        except Exception as e:
            print(f"⚠️ Could not update progress: {e}")
    
    def _on_build_completed(self):
        """Handle build completion"""
        print("✅ Flow build completed successfully!")
        
        # Show success message
        QMessageBox.information(
            self.flow_editor,
            "✅ Flow Generated Successfully!",
            "Visual flow has been automatically generated!\n\n"
            "🎨 The flow is now displayed on the canvas.\n\n"
            "You can now:\n"
            "  • Edit nodes by double-clicking\n"
            "  • Rearrange the layout by dragging\n"
            "  • Add/remove connections\n"
            "  • Save the flow for later use\n"
            "  • Execute the workflow\n\n"
            "✨ The flow is ready to run!"
        )
        
        # Update status bar
        try:
            main_window = self.recorder_panel.window()
            if hasattr(main_window, 'status'):
                main_window.status.showMessage("✅ Flow generated successfully!", 5000)
        except:
            pass
    
    def _on_build_failed(self, error: str):
        """Handle build failure"""
        print(f"❌ Flow build failed: {error}")
        
        QMessageBox.critical(
            self.flow_editor,
            "❌ Flow Generation Failed",
            f"Failed to generate visual flow:\n\n{error}\n\n"
            "Possible reasons:\n"
            "  • Recording file is corrupted\n"
            "  • Invalid action data format\n"
            "  • Missing required fields\n\n"
            "Please check the recording file and try again."
        )
    
    def _on_node_created(self, node_id: str):
        """Handle node creation event"""
        print(f"🎯 Node created: {node_id}")
    
    def _on_connection_created(self, from_id: str, to_id: str):
        """Handle connection creation event"""
        print(f"🔗 Connection created: {from_id} -> {to_id}")
    
    def _on_recording_started(self):
        """Handle recording start - initialize real-time flow"""
        print("🎬 Recording started - Enabling real-time flow generation")
        self.realtime_mode = True
        self.current_flow_nodes = []
        self.current_flow_connections = []
        self.node_counter = 0
        
        # Switch to Flow Editor tab
        self._switch_to_flow_editor_tab()
        
        # Clear canvas
        self.flow_editor.clear_flow(confirm=False)
        
        # Add START node
        from automation.flow_converter import FlowNode, ActionCategory
        start_node = FlowNode(
            id="node_start",
            node_type="start",
            title="▶️ START",
            x=100,
            y=100,
            params={},
            category=ActionCategory.CONTROL_FLOW
        )
        visual_node = self._create_visual_node_direct(start_node)
        self.current_flow_nodes.append(('node_start', visual_node))
        self.node_counter += 1
        
        print("✅ Real-time mode activated - START node created")
    
    def _on_recording_stopped(self):
        """Handle recording stop - finalize real-time flow"""
        if not self.realtime_mode:
            return
            
        print("⏹️ Recording stopped - Finalizing real-time flow")
        
        # Add END node
        from automation.flow_converter import FlowNode, ActionCategory
        
        # Calculate position for END node
        if self.current_flow_nodes:
            _, last_visual_node = self.current_flow_nodes[-1]
            last_x = last_visual_node.x()
            last_y = last_visual_node.y()
            end_x = last_x
            end_y = last_y + 150
        else:
            end_x = 100
            end_y = 250
        
        end_node = FlowNode(
            id="node_end",
            node_type="end",
            title="⏹️ END",
            x=end_x,
            y=end_y,
            params={},
            category=ActionCategory.CONTROL_FLOW
        )
        visual_node = self._create_visual_node_direct(end_node)
        
        # Connect last node to END
        if self.current_flow_nodes:
            _, last_visual_node = self.current_flow_nodes[-1]
            self._create_connection_direct(last_visual_node, visual_node)
        
        self.realtime_mode = False
        print("✅ Real-time flow completed with END node")
    
    def _add_action_with_realtime(self, action_text: str, action_data: dict | None = None):
        """Wrapper for add_action that also creates flow nodes in real-time"""
        # Call original add_action
        self._original_add_action(action_text, action_data)
        
        # If in real-time mode and we have action data, create node immediately
        if self.realtime_mode and action_data:
            self._create_realtime_node(action_data)
    
    def _create_realtime_node(self, action_data: dict):
        """Create a flow node in real-time from action data"""
        try:
            from automation.flow_converter import FlowConverter
            
            converter = FlowConverter()
            
            # Convert action to node
            node_type, title = converter._map_action_to_node_type(action_data)
            params = converter._extract_node_params(action_data)
            category = converter.analyzer.categorize_action(action_data)
            
            # Calculate position
            if self.current_flow_nodes:
                _, last_visual_node = self.current_flow_nodes[-1]
                last_x = last_visual_node.x()
                last_y = last_visual_node.y()
                new_x = last_x
                new_y = last_y + 150
            else:
                new_x = 100
                new_y = 250
            
            self.node_counter += 1
            node_id = f"node_{self.node_counter}"
            
            # Create FlowNode
            from automation.flow_converter import FlowNode
            flow_node = FlowNode(
                id=node_id,
                node_type=node_type,
                title=title,
                x=new_x,
                y=new_y,
                params=params,
                category=category
            )
            
            # Create visual node
            visual_node = self._create_visual_node_direct(flow_node)
            
            # Connect to previous node
            if self.current_flow_nodes:
                _, last_visual_node = self.current_flow_nodes[-1]
                self._create_connection_direct(last_visual_node, visual_node)
            
            # Store for next connection
            self.current_flow_nodes.append((node_id, visual_node))
            
            print(f"✨ Real-time node created: {title}")
            
        except Exception as e:
            print(f"⚠️ Failed to create real-time node: {e}")
    
    def _create_visual_node_direct(self, flow_node):
        """Create a visual node directly on canvas"""
        visual_node = self.flow_editor.add_node(
            flow_node.node_type,
            flow_node.title,
            flow_node.x,
            flow_node.y
        )
        visual_node.params = flow_node.params
        return visual_node
    
    def _create_connection_direct(self, from_node, to_node):
        """Create a connection directly between nodes"""
        try:
            from gui.visual_flow_editor import Connection
            connection = Connection(from_node, to_node, is_from_output=True)
            self.flow_editor.scene.addItem(connection)
            self.flow_editor.connections.append(connection)
            return connection
        except Exception as e:
            print(f"⚠️ Failed to create connection: {e}")
            return None
    
    def convert_recording_file(self, recording_file: str, animate: bool = True, 
                              switch_tab: bool = True):
        """
        Manually convert a recording file to visual flow
        
        Args:
            recording_file: Path to recording JSON file
            animate: Whether to animate the building process
            switch_tab: Whether to switch to Flow Editor tab
        
        This is a public API for programmatic conversion.
        """
        if switch_tab:
            self._switch_to_flow_editor_tab()
        
        self.auto_builder.set_animation_speed('normal' if animate else 'instant')
        self.auto_builder.build_from_recording(Path(recording_file), animate)
    
    def set_animation_speed(self, speed: str):
        """
        Set animation speed for flow building
        
        Args:
            speed: 'slow' (500ms), 'normal' (300ms), 'fast' (100ms), or 'instant' (0ms)
        """
        self.auto_builder.set_animation_speed(speed)
        print(f"⚙️ Animation speed set to: {speed}")


def setup_rpa_integration(main_window, enable_realtime=True):
    """
    Convenience function to setup RPA integration in main window
    
    Usage in main_window.py:
        from automation.rpa_integration import setup_rpa_integration
        
        # After creating recorder_panel and visual_flow_editor:
        self.rpa_integration = setup_rpa_integration(self, enable_realtime=True)
    
    Args:
        main_window: Main window instance
        enable_realtime: Enable real-time flow generation during recording
    """
    if not hasattr(main_window, 'recorder_panel'):
        print("⚠️ Warning: recorder_panel not found in main window")
        return None
    
    # Check for visual_flow_editor or unified_flow_editor
    flow_editor = None
    if hasattr(main_window, 'visual_flow_editor'):
        flow_editor = main_window.visual_flow_editor
    elif hasattr(main_window, 'unified_flow_editor'):
        # Use visual_editor inside unified editor
        if hasattr(main_window.unified_flow_editor, 'visual_editor'):
            flow_editor = main_window.unified_flow_editor.visual_editor
            print("ℹ️ Using visual_editor from UnifiedFlowEditor")
    
    if not flow_editor:
        print("⚠️ Warning: visual_flow_editor not found in main window")
        return None
    
    integration = RPASystemIntegration(
        recorder_panel=main_window.recorder_panel,
        flow_editor=flow_editor,
        parent=main_window,
        enable_realtime=enable_realtime
    )
    
    print("🎉 RPA System Integration setup complete!")
    print("   📹 Recorder -> 🔄 Converter -> 🎨 Flow Editor")
    if enable_realtime:
        print("   🎬 REAL-TIME MODE: Flow builds as you record!")
    print("   All systems connected and ready!")
    
    return integration


if __name__ == "__main__":
    print("RPA Integration Module")
    print("======================")
    print()
    print("This module connects the complete RPA system:")
    print("  1. Recorder Panel - Captures user actions")
    print("  2. Flow Converter - Analyzes and converts actions")
    print("  3. Visual Flow Editor - Displays and edits flows")
    print("  4. Animated Builder - Creates flows with smooth animations")
    print()
    print("To use, import setup_rpa_integration() in your main window.")
