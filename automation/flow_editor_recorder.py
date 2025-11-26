"""
Flow Editor Action Recorder
Ghi lại TẤT CẢ thao tác của người dùng trên Flow Editor
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional


class FlowEditorRecorder:
    """
    Recorder cho Flow Editor - Ghi lại mọi thao tác:
    - Add node
    - Delete node
    - Move node
    - Edit node
    - Connect nodes
    - Disconnect nodes
    - Edit connection
    - Change zoom/pan
    - Undo/Redo
    """
    
    def __init__(self, output_dir: str = "recordings/test"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.is_recording = False
        self.session_id: Optional[str] = None
        self.start_time: Optional[datetime] = None
        self.actions: List[Dict[str, Any]] = []
        
        # Snapshot of initial state
        self.initial_state: Optional[Dict[str, Any]] = None
    
    def start_recording(self, initial_state: Optional[Dict[str, Any]] = None) -> str:
        """Bắt đầu recording"""
        if self.is_recording:
            return self.session_id or ""
        
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.start_time = datetime.now()
        self.is_recording = True
        self.actions = []
        self.initial_state = initial_state
        
        # Record session start
        self._add_action({
            "type": "session_start",
            "session_id": self.session_id,
            "initial_state": initial_state
        })
        
        print(f"🎬 Flow Editor Recording started: {self.session_id}")
        return self.session_id
    
    def stop_recording(self, final_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Dừng recording và save file"""
        if not self.is_recording:
            return {}
        
        # Record session end
        self._add_action({
            "type": "session_end",
            "session_id": self.session_id,
            "final_state": final_state,
            "total_actions": len(self.actions)
        })
        
        self.is_recording = False
        
        # Save to file
        filepath = self._save_to_file()
        
        result = {
            "session_id": self.session_id,
            "filepath": str(filepath),
            "total_actions": len(self.actions),
            "duration": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        }
        
        print(f"⏹️ Flow Editor Recording stopped: {self.session_id}")
        print(f"💾 Saved to: {filepath}")
        print(f"📊 Total actions: {len(self.actions)}")
        
        return result
    
    def record_add_node(self, node_id: str, node_type: str, position: tuple, data: Dict[str, Any]):
        """Ghi lại thao tác thêm node"""
        self._add_action({
            "type": "add_node",
            "node_id": node_id,
            "node_type": node_type,
            "position": {"x": position[0], "y": position[1]},
            "data": data
        })
    
    def record_delete_node(self, node_id: str, node_data: Dict[str, Any]):
        """Ghi lại thao tác xóa node"""
        self._add_action({
            "type": "delete_node",
            "node_id": node_id,
            "node_data": node_data
        })
    
    def record_move_node(self, node_id: str, old_position: tuple, new_position: tuple):
        """Ghi lại thao tác di chuyển node"""
        self._add_action({
            "type": "move_node",
            "node_id": node_id,
            "old_position": {"x": old_position[0], "y": old_position[1]},
            "new_position": {"x": new_position[0], "y": new_position[1]}
        })
    
    def record_edit_node(self, node_id: str, old_data: Dict[str, Any], new_data: Dict[str, Any]):
        """Ghi lại thao tác chỉnh sửa node"""
        self._add_action({
            "type": "edit_node",
            "node_id": node_id,
            "old_data": old_data,
            "new_data": new_data,
            "changes": self._get_changes(old_data, new_data)
        })
    
    def record_connect_nodes(self, connection_id: str, source_id: str, target_id: str, 
                            source_port: Optional[str] = None, target_port: Optional[str] = None):
        """Ghi lại thao tác kết nối nodes"""
        self._add_action({
            "type": "connect_nodes",
            "connection_id": connection_id,
            "source_node": source_id,
            "target_node": target_id,
            "source_port": source_port,
            "target_port": target_port
        })
    
    def record_disconnect_nodes(self, connection_id: str, source_id: str, target_id: str):
        """Ghi lại thao tác ngắt kết nối"""
        self._add_action({
            "type": "disconnect_nodes",
            "connection_id": connection_id,
            "source_node": source_id,
            "target_node": target_id
        })
    
    def record_zoom(self, old_zoom: float, new_zoom: float):
        """Ghi lại thao tác zoom"""
        self._add_action({
            "type": "zoom",
            "old_zoom": old_zoom,
            "new_zoom": new_zoom
        })
    
    def record_pan(self, old_offset: tuple, new_offset: tuple):
        """Ghi lại thao tác pan (di chuyển canvas)"""
        self._add_action({
            "type": "pan",
            "old_offset": {"x": old_offset[0], "y": old_offset[1]},
            "new_offset": {"x": new_offset[0], "y": new_offset[1]}
        })
    
    def record_select_node(self, node_id: str):
        """Ghi lại thao tác chọn node"""
        self._add_action({
            "type": "select_node",
            "node_id": node_id
        })
    
    def record_deselect_node(self, node_id: str):
        """Ghi lại thao tác bỏ chọn node"""
        self._add_action({
            "type": "deselect_node",
            "node_id": node_id
        })
    
    def record_undo(self, action_data: Dict[str, Any]):
        """Ghi lại thao tác undo"""
        self._add_action({
            "type": "undo",
            "undone_action": action_data
        })
    
    def record_redo(self, action_data: Dict[str, Any]):
        """Ghi lại thao tác redo"""
        self._add_action({
            "type": "redo",
            "redone_action": action_data
        })
    
    def record_clear_all(self, cleared_nodes: List[Dict[str, Any]], 
                        cleared_connections: List[Dict[str, Any]]):
        """Ghi lại thao tác xóa tất cả"""
        self._add_action({
            "type": "clear_all",
            "cleared_nodes_count": len(cleared_nodes),
            "cleared_connections_count": len(cleared_connections),
            "cleared_nodes": cleared_nodes,
            "cleared_connections": cleared_connections
        })
    
    def record_load_flow(self, flow_data: Dict[str, Any], source_file: Optional[str] = None):
        """Ghi lại thao tác load flow từ file"""
        self._add_action({
            "type": "load_flow",
            "source_file": source_file,
            "nodes_count": len(flow_data.get("nodes", [])),
            "connections_count": len(flow_data.get("connections", [])),
            "flow_data": flow_data
        })
    
    def record_save_flow(self, flow_data: Dict[str, Any], target_file: str):
        """Ghi lại thao tác save flow"""
        self._add_action({
            "type": "save_flow",
            "target_file": target_file,
            "nodes_count": len(flow_data.get("nodes", [])),
            "connections_count": len(flow_data.get("connections", []))
        })
    
    def record_custom_action(self, action_type: str, action_data: Dict[str, Any]):
        """Ghi lại thao tác tùy chỉnh"""
        self._add_action({
            "type": action_type,
            **action_data
        })
    
    def _add_action(self, action_data: Dict[str, Any]):
        """Thêm action vào history"""
        if not self.is_recording:
            return
        
        # Add timestamp
        action_data["timestamp"] = datetime.now().isoformat()
        action_data["action_index"] = len(self.actions)
        
        self.actions.append(action_data)
        
        # Log to console
        action_type = action_data.get("type", "unknown")
        print(f"📝 Recorded: {action_type}")
    
    def _get_changes(self, old_data: Dict[str, Any], new_data: Dict[str, Any]) -> Dict[str, Dict]:
        """Tìm các thay đổi giữa old và new data"""
        changes = {}
        
        # Check all keys in both dicts
        all_keys = set(old_data.keys()) | set(new_data.keys())
        
        for key in all_keys:
            old_value = old_data.get(key)
            new_value = new_data.get(key)
            
            if old_value != new_value:
                changes[key] = {
                    "old": old_value,
                    "new": new_value
                }
        
        return changes
    
    def _save_to_file(self) -> Path:
        """Lưu recording vào file"""
        filepath = self.output_dir / f"flow_recording_{self.session_id}.json"
        
        recording_data = {
            "version": "1.0",
            "type": "flow_editor_recording",
            "session_id": self.session_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": datetime.now().isoformat(),
            "duration_seconds": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0,
            "total_actions": len(self.actions),
            "initial_state": self.initial_state,
            "actions": self.actions,
            "statistics": self._get_statistics()
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(recording_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def _get_statistics(self) -> Dict[str, Any]:
        """Tính toán thống kê"""
        stats = {
            "total_actions": len(self.actions),
            "by_type": {}
        }
        
        for action in self.actions:
            action_type = action.get("type", "unknown")
            stats["by_type"][action_type] = stats["by_type"].get(action_type, 0) + 1
        
        return stats
    
    def get_actions(self) -> List[Dict[str, Any]]:
        """Lấy danh sách actions"""
        return self.actions.copy()
    
    def get_status(self) -> Dict[str, Any]:
        """Lấy trạng thái hiện tại"""
        return {
            "is_recording": self.is_recording,
            "session_id": self.session_id,
            "total_actions": len(self.actions),
            "duration": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        }


# Singleton instance
_recorder_instance: Optional[FlowEditorRecorder] = None


def get_flow_recorder() -> FlowEditorRecorder:
    """Get or create Flow Editor Recorder instance"""
    global _recorder_instance
    if _recorder_instance is None:
        _recorder_instance = FlowEditorRecorder()
    return _recorder_instance
