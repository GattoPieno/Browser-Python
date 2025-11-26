"""
Workflow Engine - Executes automation workflows
"""
from automation.actions import ActionFactory, ActionType

class WorkflowEngine:
    def __init__(self, nodes, connections, context):
        self.nodes = nodes
        self.connections = connections
        self.context = context
        self.execution_list = self._build_execution_list()

    def _build_execution_list(self):
        # Build execution list from nodes and connections
        execution_list = []
        visited = set()
        for node in self.nodes:
            node_id = node.get('id')
            if node_id in visited:
                continue
            visited.add(node_id)
            if node.get('type') == 'start':
                continue  # Skip start node
            execution_list.append(node)
        return execution_list

    def run(self):
        results = []
        for node in self.execution_list:
            try:
                action_type_str = node.get('type').upper()
                action_type = ActionType[action_type_str] if action_type_str in ActionType.__members__ else None
                params = node.get('params', {})
                if not action_type:
                    results.append({'node': node, 'result': 'Unknown node type'})
                    continue
                action = ActionFactory.create_action(action_type, params)
                result = action.execute(self.context)
                results.append({'node': node, 'result': result})
            except Exception as e:
                results.append({'node': node, 'result': f'Error: {str(e)}'})
        return results
