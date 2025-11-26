"""
Flow Converter - Convert recorded actions to visual flow nodes
This module bridges the gap between recorded actions and visual flow representation
"""
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json
from pathlib import Path


class ActionCategory(Enum):
    """Categories for grouping similar actions"""
    BROWSER = "browser"
    NAVIGATION = "navigation"
    INTERACTION = "interaction"
    DATA_EXTRACTION = "data_extraction"
    VALIDATION = "validation"
    CONTROL_FLOW = "control_flow"
    WAIT = "wait"


@dataclass
class FlowNode:
    """Represents a node in the visual flow"""
    id: str
    node_type: str
    title: str
    x: int
    y: int
    params: Dict[str, Any]
    category: ActionCategory
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'type': self.node_type,
            'title': self.title,
            'x': self.x,
            'y': self.y,
            'params': self.params,
            'category': self.category.value
        }


@dataclass
class FlowConnection:
    """Represents a connection between two nodes"""
    from_node_id: str
    to_node_id: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'from': self.from_node_id,
            'to': self.to_node_id
        }


class ActionAnalyzer:
    """Analyze recorded actions to understand patterns and context"""
    
    def __init__(self):
        self.action_patterns = {
            'url_change': ['navigate', 'url', 'goto'],
            'click': ['click', 'press', 'tap'],
            'type': ['type', 'input', 'enter', 'fill'],
            'wait': ['wait', 'sleep', 'delay'],
            'scroll': ['scroll', 'scrollTo'],
            'screenshot': ['screenshot', 'capture'],
            'extract': ['extract', 'get', 'read', 'scrape']
        }
    
    def categorize_action(self, action: Dict[str, Any]) -> ActionCategory:
        """Categorize an action based on its type and properties"""
        action_type = action.get('action', '').lower()
        
        # Browser actions
        if any(keyword in action_type for keyword in ['browser', 'open', 'close', 'launch']):
            return ActionCategory.BROWSER
        
        # Navigation
        if any(keyword in action_type for keyword in self.action_patterns['url_change']):
            return ActionCategory.NAVIGATION
        
        # Interaction
        if any(keyword in action_type for keyword in self.action_patterns['click'] + self.action_patterns['type']):
            return ActionCategory.INTERACTION
        
        # Data extraction
        if any(keyword in action_type for keyword in self.action_patterns['extract']):
            return ActionCategory.DATA_EXTRACTION
        
        # Wait/Delay
        if any(keyword in action_type for keyword in self.action_patterns['wait']):
            return ActionCategory.WAIT
        
        return ActionCategory.CONTROL_FLOW
    
    def detect_loops(self, actions: List[Dict[str, Any]]) -> List[Tuple[int, int]]:
        """Detect repetitive patterns that could be loops"""
        loops = []
        
        # Simple pattern detection: find repeated sequences
        for i in range(len(actions) - 3):
            sequence = actions[i:i+3]
            # Look for the same sequence later
            for j in range(i+3, len(actions) - 2):
                if self._sequences_match(sequence, actions[j:j+3]):
                    loops.append((i, j+2))
                    break
        
        return loops
    
    def _sequences_match(self, seq1: List[Dict], seq2: List[Dict]) -> bool:
        """Check if two action sequences are similar"""
        if len(seq1) != len(seq2):
            return False
        
        for a1, a2 in zip(seq1, seq2):
            if a1.get('action') != a2.get('action'):
                return False
            # Check selector similarity (same element type)
            if 'selector' in a1 and 'selector' in a2:
                if not self._selectors_similar(a1['selector'], a2['selector']):
                    return False
        
        return True
    
    def _selectors_similar(self, sel1: str, sel2: str) -> bool:
        """Check if two selectors target similar elements"""
        # Simple heuristic: same tag and class
        parts1 = sel1.split('.')
        parts2 = sel2.split('.')
        return parts1[0] == parts2[0] if parts1 and parts2 else False
    
    def group_actions(self, actions: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """Group related actions together"""
        if not actions:
            return []
        
        groups = []
        current_group = [actions[0]]
        current_category = self.categorize_action(actions[0])
        
        for action in actions[1:]:
            category = self.categorize_action(action)
            
            # Group actions of the same category or closely related
            if category == current_category or self._are_related(current_category, category):
                current_group.append(action)
            else:
                groups.append(current_group)
                current_group = [action]
                current_category = category
        
        if current_group:
            groups.append(current_group)
        
        return groups
    
    def _are_related(self, cat1: ActionCategory, cat2: ActionCategory) -> bool:
        """Check if two categories are closely related"""
        related_pairs = [
            (ActionCategory.NAVIGATION, ActionCategory.WAIT),
            (ActionCategory.INTERACTION, ActionCategory.WAIT),
            (ActionCategory.INTERACTION, ActionCategory.DATA_EXTRACTION),
        ]
        return (cat1, cat2) in related_pairs or (cat2, cat1) in related_pairs


class FlowLayoutEngine:
    """Calculate optimal positions for nodes in the visual flow"""
    
    def __init__(self, start_x: int = 100, start_y: int = 100, 
                 horizontal_spacing: int = 200, vertical_spacing: int = 100):
        self.start_x = start_x
        self.start_y = start_y
        self.horizontal_spacing = horizontal_spacing
        self.vertical_spacing = vertical_spacing
        self.current_x = start_x
        self.current_y = start_y
        self.max_y = start_y
    
    def calculate_position(self, node_index: int, total_nodes: int, 
                          is_branch: bool = False) -> Tuple[int, int]:
        """Calculate position for a node"""
        if is_branch:
            # Branch nodes go down and slightly right
            x = self.current_x + self.horizontal_spacing // 2
            y = self.current_y + self.vertical_spacing
        else:
            # Normal flow: left to right
            x = self.start_x + (node_index * self.horizontal_spacing)
            y = self.start_y
        
        return x, y
    
    def calculate_grid_layout(self, num_nodes: int, max_per_row: int = 5) -> List[Tuple[int, int]]:
        """Calculate grid layout for multiple nodes"""
        positions = []
        
        for i in range(num_nodes):
            row = i // max_per_row
            col = i % max_per_row
            
            x = self.start_x + (col * self.horizontal_spacing)
            y = self.start_y + (row * self.vertical_spacing)
            
            positions.append((x, y))
        
        return positions
    
    def calculate_hierarchical_layout(self, nodes: List[FlowNode], 
                                     connections: List[FlowConnection]) -> Dict[str, Tuple[int, int]]:
        """Calculate hierarchical layout based on node connections"""
        # Build dependency graph
        graph = self._build_dependency_graph(nodes, connections)
        
        # Calculate levels (topological sort)
        levels = self._calculate_levels(graph)
        
        # Assign positions based on levels
        positions = {}
        for level, node_ids in levels.items():
            num_in_level = len(node_ids)
            level_width = num_in_level * self.horizontal_spacing
            start_x = self.start_x - (level_width // 2) + (level_width // num_in_level // 2)
            
            for i, node_id in enumerate(node_ids):
                x = start_x + (i * self.horizontal_spacing)
                y = self.start_y + (level * self.vertical_spacing)
                positions[node_id] = (x, y)
        
        return positions
    
    def _build_dependency_graph(self, nodes: List[FlowNode], 
                               connections: List[FlowConnection]) -> Dict[str, List[str]]:
        """Build a dependency graph from connections"""
        graph = {node.id: [] for node in nodes}
        
        for conn in connections:
            if conn.from_node_id in graph:
                graph[conn.from_node_id].append(conn.to_node_id)
        
        return graph
    
    def _calculate_levels(self, graph: Dict[str, List[str]]) -> Dict[int, List[str]]:
        """Calculate hierarchical levels using BFS"""
        levels = {}
        visited = set()
        
        # Find root nodes (no incoming edges)
        all_targets = set()
        for targets in graph.values():
            all_targets.update(targets)
        
        roots = [node_id for node_id in graph.keys() if node_id not in all_targets]
        
        # BFS to assign levels
        queue = [(root, 0) for root in roots]
        
        while queue:
            node_id, level = queue.pop(0)
            
            if node_id in visited:
                continue
            
            visited.add(node_id)
            
            if level not in levels:
                levels[level] = []
            levels[level].append(node_id)
            
            # Add children to queue
            if node_id in graph:
                for child in graph[node_id]:
                    queue.append((child, level + 1))
        
        return levels


class FlowConverter:
    """Main converter class - converts recorded actions to visual flow"""
    
    def __init__(self):
        self.analyzer = ActionAnalyzer()
        self.layout_engine = FlowLayoutEngine()
        self.node_id_counter = 0
    
    def convert_recording_to_flow(self, recording_file: Path) -> Dict[str, Any]:
        """
        Convert a recording JSON file to a visual flow representation
        
        Args:
            recording_file: Path to the recording JSON file
        
        Returns:
            Dictionary containing nodes and connections for visual flow
        """
        # Load recording
        with open(recording_file, 'r', encoding='utf-8') as f:
            recording = json.load(f)
        
        actions = recording.get('actions', [])
        
        if not actions:
            return {
                'nodes': [],
                'connections': [],
                'metadata': {
                    'source': str(recording_file),
                    'total_actions': 0
                }
            }
        
        # Analyze and convert actions
        nodes, connections = self._convert_actions_to_nodes(actions)
        
        # Apply layout
        positions = self.layout_engine.calculate_hierarchical_layout(nodes, connections)
        
        # Update node positions
        for node in nodes:
            if node.id in positions:
                node.x, node.y = positions[node.id]
        
        return {
            'nodes': [node.to_dict() for node in nodes],
            'connections': [conn.to_dict() for conn in connections],
            'metadata': {
                'source': str(recording_file),
                'total_actions': len(actions),
                'total_nodes': len(nodes),
                'recording_info': {
                    'created_at': recording.get('created_at'),
                    'duration': recording.get('duration'),
                    'version': recording.get('version')
                }
            }
        }
    
    def _convert_actions_to_nodes(self, actions: List[Dict[str, Any]]) -> Tuple[List[FlowNode], List[FlowConnection]]:
        """Convert list of actions to flow nodes and connections"""
        nodes = []
        connections = []
        
        # Add START node
        start_node = self._create_start_node()
        nodes.append(start_node)
        previous_node_id = start_node.id
        
        # Group related actions
        action_groups = self.analyzer.group_actions(actions)
        
        # Convert each group to nodes
        for group in action_groups:
            group_nodes = self._convert_action_group_to_nodes(group)
            nodes.extend(group_nodes)
            
            # Connect to previous node
            if group_nodes:
                connections.append(FlowConnection(previous_node_id, group_nodes[0].id))
                
                # Connect nodes within group
                for i in range(len(group_nodes) - 1):
                    connections.append(FlowConnection(group_nodes[i].id, group_nodes[i+1].id))
                
                previous_node_id = group_nodes[-1].id
        
        # Add END node
        end_node = self._create_end_node()
        nodes.append(end_node)
        connections.append(FlowConnection(previous_node_id, end_node.id))
        
        return nodes, connections
    
    def _convert_action_group_to_nodes(self, actions: List[Dict[str, Any]]) -> List[FlowNode]:
        """Convert a group of related actions to nodes"""
        nodes = []
        
        for action in actions:
            node = self._action_to_node(action)
            if node:
                nodes.append(node)
        
        return nodes
    
    def _action_to_node(self, action: Dict[str, Any]) -> Optional[FlowNode]:
        """Convert a single action to a flow node"""
        category = self.analyzer.categorize_action(action)
        
        # Map action type to node type
        node_type, title = self._map_action_to_node_type(action)
        
        # Extract parameters
        params = self._extract_node_params(action)
        
        # Create node
        node = FlowNode(
            id=self._generate_node_id(),
            node_type=node_type,
            title=title,
            x=0,  # Will be calculated by layout engine
            y=0,
            params=params,
            category=category
        )
        
        return node
    
    def _map_action_to_node_type(self, action: Dict[str, Any]) -> Tuple[str, str]:
        """Map recorded action to visual node type"""
        action_type = action.get('action', '').lower()
        
        # Navigation actions
        if 'navigate' in action_type or 'goto' in action_type:
            url = action.get('url', 'URL')
            return ('open_url', f"🌐 Navigate: {url[:30]}")
        
        # Click actions
        if 'click' in action_type:
            selector = action.get('selector', 'element')
            return ('click', f"👆 Click: {self._simplify_selector(selector)}")
        
        # Type actions
        if 'type' in action_type or 'input' in action_type:
            value = action.get('value', 'text')
            return ('type_text', f"⌨️ Type: {value[:20]}")
        
        # Wait actions
        if 'wait' in action_type or 'sleep' in action_type:
            duration = action.get('duration', action.get('timeout', '?'))
            return ('sleep', f"⏱️ Wait: {duration}s")
        
        # Screenshot
        if 'screenshot' in action_type:
            return ('screenshot', "📸 Screenshot")
        
        # Scroll
        if 'scroll' in action_type:
            return ('scroll', "📜 Scroll")
        
        # Extract/Get data
        if any(keyword in action_type for keyword in ['extract', 'get', 'read']):
            return ('get_value', f"📊 Extract Data")
        
        # Default
        return ('comment', f"💬 {action_type}")
    
    def _simplify_selector(self, selector: str) -> str:
        """Simplify CSS selector for display"""
        if not selector:
            return "element"
        
        # Take the last part if it's too long
        parts = selector.split(' ')
        if len(parts) > 2:
            return f"...{parts[-1][:20]}"
        
        return selector[:30]
    
    def _extract_node_params(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Extract parameters from action for node configuration"""
        params = {}
        
        # Common parameters
        if 'url' in action:
            params['url'] = action['url']
        
        if 'selector' in action:
            params['selector'] = action['selector']
        
        if 'value' in action:
            params['value'] = action['value']
        
        if 'duration' in action:
            params['duration'] = action['duration']
        
        if 'timeout' in action:
            params['timeout'] = action['timeout']
        
        if 'x' in action and 'y' in action:
            params['position'] = {'x': action['x'], 'y': action['y']}
        
        # Store original action for reference
        params['_original_action'] = action
        
        return params
    
    def _create_start_node(self) -> FlowNode:
        """Create START node"""
        return FlowNode(
            id=self._generate_node_id(),
            node_type='start',
            title='▶️ START',
            x=0,
            y=0,
            params={},
            category=ActionCategory.CONTROL_FLOW
        )
    
    def _create_end_node(self) -> FlowNode:
        """Create END node"""
        return FlowNode(
            id=self._generate_node_id(),
            node_type='terminate',
            title='⏹️ END',
            x=0,
            y=0,
            params={},
            category=ActionCategory.CONTROL_FLOW
        )
    
    def _generate_node_id(self) -> str:
        """Generate unique node ID"""
        self.node_id_counter += 1
        return f"node_{self.node_id_counter}"
    
    def optimize_flow(self, nodes: List[FlowNode], connections: List[FlowConnection]) -> Tuple[List[FlowNode], List[FlowConnection]]:
        """Optimize flow by merging similar actions and removing redundancies"""
        optimized_nodes = []
        optimized_connections = []
        
        # Group consecutive similar actions
        i = 0
        while i < len(nodes):
            node = nodes[i]
            
            # Look ahead for similar nodes
            similar_group = [node]
            j = i + 1
            
            while j < len(nodes) and self._nodes_similar(node, nodes[j]):
                similar_group.append(nodes[j])
                j += 1
            
            # If we found similar nodes, merge them
            if len(similar_group) > 2:
                merged_node = self._merge_nodes(similar_group)
                optimized_nodes.append(merged_node)
                i = j
            else:
                optimized_nodes.append(node)
                i += 1
        
        # Rebuild connections
        # ... (implementation for connection rebuilding)
        
        return optimized_nodes, optimized_connections
    
    def _nodes_similar(self, node1: FlowNode, node2: FlowNode) -> bool:
        """Check if two nodes are similar enough to merge"""
        return (node1.node_type == node2.node_type and 
                node1.category == node2.category)
    
    def _merge_nodes(self, nodes: List[FlowNode]) -> FlowNode:
        """Merge similar nodes into a loop or batch node"""
        first_node = nodes[0]
        
        return FlowNode(
            id=first_node.id,
            node_type='loop',
            title=f"🔄 Loop {len(nodes)}x: {first_node.title}",
            x=first_node.x,
            y=first_node.y,
            params={
                'iterations': len(nodes),
                'original_nodes': [n.to_dict() for n in nodes]
            },
            category=ActionCategory.CONTROL_FLOW
        )


def convert_recording_to_visual_flow(recording_file: str) -> Dict[str, Any]:
    """
    Convenience function to convert recording to visual flow
    
    Args:
        recording_file: Path to recording JSON file
    
    Returns:
        Flow data ready for visualization
    """
    converter = FlowConverter()
    return converter.convert_recording_to_flow(Path(recording_file))


if __name__ == "__main__":
    # Test conversion
    import sys
    
    if len(sys.argv) > 1:
        recording_file = sys.argv[1]
        result = convert_recording_to_visual_flow(recording_file)
        
        print(f"✅ Converted {result['metadata']['total_actions']} actions to {result['metadata']['total_nodes']} nodes")
        print(f"📊 Flow structure:")
        print(f"   - Nodes: {len(result['nodes'])}")
        print(f"   - Connections: {len(result['connections'])}")
        
        # Save flow
        output_file = recording_file.replace('.json', '_flow.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Flow saved to: {output_file}")
    else:
        print("Usage: python flow_converter.py <recording_file.json>")
