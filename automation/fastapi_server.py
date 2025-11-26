"""
FastAPI WebSocket Server for Real-time Recording
Central hub that receives actions from browser and broadcasts to Flow Editor
"""
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
from datetime import datetime
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Real-time Automation Recorder")

# Enable CORS for browser connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ConnectionManager:
    """Manages WebSocket connections and broadcasts"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.action_history: List[Dict[str, Any]] = []
        
    async def connect(self, websocket: WebSocket):
        """Accept new connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"✅ Client connected. Total: {len(self.active_connections)}")
        
        # Send action history to new client
        if self.action_history:
            await websocket.send_json({
                "type": "history",
                "actions": self.action_history
            })
            logger.info(f"📤 Sent {len(self.action_history)} actions from history")
    
    def disconnect(self, websocket: WebSocket):
        """Remove connection"""
        self.active_connections.remove(websocket)
        logger.info(f"❌ Client disconnected. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients"""
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to client: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    def add_to_history(self, action: Dict[str, Any]):
        """Add action to history"""
        self.action_history.append(action)
        
        # Keep only last 1000 actions
        if len(self.action_history) > 1000:
            self.action_history = self.action_history[-1000:]
    
    def clear_history(self):
        """Clear action history"""
        self.action_history = []
        logger.info("🗑️ Action history cleared")


# Global connection manager
manager = ConnectionManager()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Real-time Automation Recorder",
        "active_connections": len(manager.active_connections),
        "actions_recorded": len(manager.action_history),
        "timestamp": datetime.now().isoformat()
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Main WebSocket endpoint
    Handles connections from both Browser Recorder and Flow Editor
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                msg_type = message.get("type")
                
                logger.info(f"📨 Received: {msg_type}")
                
                # Handle different message types
                if msg_type == "action":
                    # Action from browser recorder
                    action_data = message.get("data", {})
                    
                    # Add timestamp if not present
                    if "timestamp" not in action_data:
                        action_data["timestamp"] = datetime.now().isoformat()
                    
                    # Add to history
                    manager.add_to_history(action_data)
                    
                    # Broadcast to all clients (Flow Editor)
                    await manager.broadcast({
                        "type": "action",
                        "data": action_data
                    })
                    
                    logger.info(f"📝 Action recorded: {action_data.get('action_type')} - XPath: {action_data.get('xpath', 'N/A')}")
                
                elif msg_type == "start_recording":
                    # Clear history for new recording
                    manager.clear_history()
                    await manager.broadcast({
                        "type": "recording_started",
                        "timestamp": datetime.now().isoformat()
                    })
                    logger.info("🔴 Recording started")
                
                elif msg_type == "stop_recording":
                    # Recording stopped
                    await manager.broadcast({
                        "type": "recording_stopped",
                        "total_actions": len(manager.action_history),
                        "timestamp": datetime.now().isoformat()
                    })
                    logger.info(f"⏹️ Recording stopped. Total actions: {len(manager.action_history)}")
                
                elif msg_type == "clear":
                    # Clear all actions
                    manager.clear_history()
                    await manager.broadcast({
                        "type": "cleared",
                        "timestamp": datetime.now().isoformat()
                    })
                
                elif msg_type == "ping":
                    # Health check
                    await websocket.send_json({
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    })
                
                elif msg_type == "get_history":
                    # Send history to requesting client
                    await websocket.send_json({
                        "type": "history",
                        "actions": manager.action_history
                    })
                
                else:
                    logger.warning(f"⚠️ Unknown message type: {msg_type}")
            
            except json.JSONDecodeError:
                logger.error(f"⚠️ Invalid JSON: {data}")
            except Exception as e:
                logger.error(f"❌ Error processing message: {e}")
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"❌ WebSocket error: {e}")
        manager.disconnect(websocket)


def run_server(host: str = "127.0.0.1", port: int = 8000):
    """Run the FastAPI server"""
    logger.info("="*60)
    logger.info("🎬 REAL-TIME AUTOMATION RECORDER (FastAPI)")
    logger.info("="*60)
    logger.info(f"📡 Host: {host}")
    logger.info(f"🔌 Port: {port}")
    logger.info(f"🌐 WebSocket: ws://{host}:{port}/ws")
    logger.info(f"🏥 Health Check: http://{host}:{port}/")
    logger.info("="*60)
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info",
        access_log=True
    )


if __name__ == "__main__":
    run_server()
