"""
Visual Flow Builder - Tạo workflow dạng visual diagram
Build flows like: (Start) → [Action 1] → [Action 2] → ...
"""

from gui.visual_flow_editor import VisualFlowEditor, NodeType
from PyQt6.QtWidgets import QApplication
import sys


class FlowBuilder:
    """Helper class to build visual flows easily."""
    
    def __init__(self, editor: VisualFlowEditor):
        """
        Args:
            editor: VisualFlowEditor instance
        """
        self.editor = editor
        self.nodes = []
        self.current_x = 100
        self.current_y = 100
        self.vertical_spacing = 120
        self.horizontal_spacing = 250
    
    def add_start(self, title="▶️ Start"):
        """Add start node."""
        node = self.editor.add_node(NodeType.START, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        return node
    
    def add_open_app(self, app_name: str):
        """Add open app node."""
        title = f"📱 Open {app_name}"
        node = self.editor.add_node(NodeType.EMPTY_CHROME, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        # Auto-connect to previous
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        return node
    
    def add_navigate(self, url: str):
        """Add navigate to URL node."""
        title = f"🌐 Go to {url}"
        node = self.editor.add_node(NodeType.OPEN_URL, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        # Auto-connect
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        return node
    
    def add_input_text(self, text: str, selector: str = ""):
        """Add input text node."""
        if selector:
            title = f"⌨️ Input '{text}' into {selector}"
        else:
            title = f"⌨️ Input '{text}'"
        node = self.editor.add_node(NodeType.TYPE_TEXT, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        # Auto-connect
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        return node
    
    def add_press_key(self, key: str):
        """Add press key node."""
        title = f"⏎ Press {key.title()}"
        node = self.editor.add_node(NodeType.PRESS_KEY, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        
        # Auto-connect
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        
        return node
    
    def add_click(self, description: str = "", xpath: str = ""):
        """Add click node."""
        if description:
            title = f"👆 Click {description}"
        elif xpath:
            title = f"👆 Click at XPath"
        else:
            title = "👆 Click"
        node = self.editor.add_node(NodeType.CLICK, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        # Auto-connect
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        return node
    
    def add_wait(self, seconds: float):
        """Add wait/delay node."""
        title = f"⏳ Wait {seconds}s"
        node = self.editor.add_node(NodeType.SLEEP, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        # Auto-connect
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        return node
    
    def add_scroll(self, direction: str, amount: int = 3):
        """Add scroll node."""
        title = f"📜 Scroll {direction} ({amount})"
        node = self.editor.add_node(NodeType.SCROLL, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        
        # Auto-connect
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        
        return node
    
    def add_custom(self, node_type: str, title: str):
        """Add custom node."""
        node = self.editor.add_node(node_type, title, self.current_x, self.current_y)
        self.nodes.append(node)
        self.current_y += self.vertical_spacing
        
        # Auto-connect
        if len(self.nodes) >= 2:
            from gui.visual_flow_editor import Connection
            conn = Connection(self.nodes[-2], node, is_from_output=True)
            self.editor.scene.addItem(conn)
            if hasattr(self.editor, 'connections'):
                self.editor.connections.append(conn)
        
        return node
    
    def new_branch(self, from_node_index: int = -1):
        """Start a new branch from a specific node."""
        if from_node_index < 0:
            from_node_index = len(self.nodes) + from_node_index
        
        # Move to the right
        self.current_x += self.horizontal_spacing
        
        # Reset Y to branch point
        branch_node = self.nodes[from_node_index]
        self.current_y = branch_node.y() + self.vertical_spacing
        
        return branch_node
    
    def reset_position(self, x: int = 100, y: int = 100):
        """Reset position for new flow section."""
        self.current_x = x
        self.current_y = y
    
    def get_all_nodes(self):
        """Get all created nodes."""
        return self.nodes


def demo_google_search_flow():
    """Demo: Build Google Search flow"""
    app = QApplication(sys.argv)
    
    # Create editor
    from gui.main_window import MainWindow
    window = MainWindow()
    window.show()
    
    # Get flow editor from tabs (fallback to findChild)
    # flow_tab = window.tabs.widget(2)  # Flow Editor is 3rd tab
    # editor = flow_tab.editor
    from gui.visual_flow_editor import VisualFlowEditor
    editor = window.findChild(VisualFlowEditor)
    
    # Build flow using FlowBuilder
    builder = FlowBuilder(editor)
    
    # Build the flow
    print("Building flow: Google Search - OpenAI")
    print("=" * 50)
    
    builder.add_start("▶️ Start")
    builder.add_open_app("Chrome")
    builder.add_navigate("https://google.com")
    builder.add_input_text("openai", "search box")
    builder.add_press_key("Enter")
    builder.add_click("search result", xpath="//div[@id='search']//div[@class='g'][1]//a")
    
    print(f"✅ Created {len(builder.nodes)} nodes")
    print(f"✅ Auto-connected with flow lines")
    
    # Save the flow
    editor.export_to_workflow()
    print("💾 Saved to: examples/workflows/google_search_openai_visual.json")
    
    sys.exit(app.exec())


def demo_complex_flow_with_branches():
    """Demo: Complex flow with branches"""
    app = QApplication(sys.argv)
    
    from gui.main_window import MainWindow
    window = MainWindow()
    window.show()
    
    # flow_tab = window.tabs.widget(2)
    # editor = flow_tab.editor
    from gui.visual_flow_editor import VisualFlowEditor
    editor = window.findChild(VisualFlowEditor)
    
    builder = FlowBuilder(editor)
    
    print("Building complex flow with branches")
    print("=" * 50)
    
    # Main flow
    builder.add_start()
    builder.add_open_app("Chrome")
    builder.add_navigate("https://example.com")
    builder.add_custom(NodeType.CONDITION, "❓ Check if logged in")
    
    # Branch 1: Not logged in
    builder.new_branch(-1)
    builder.add_click("Login button")
    builder.add_input_text("username", "username field")
    builder.add_input_text("password", "password field")
    builder.add_click("Submit")
    
    # Branch 2: Already logged in
    builder.new_branch(-5)  # Go back to check node
    builder.add_navigate("https://example.com/dashboard")
    builder.add_click("Profile")
    
    print(f"✅ Created complex flow with {len(builder.nodes)} nodes")
    
    sys.exit(app.exec())


if __name__ == "__main__":
    # Run demo
    demo_google_search_flow()
    
    # Or run complex demo
    # demo_complex_flow_with_branches()
