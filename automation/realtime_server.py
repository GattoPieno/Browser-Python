"""
Real-time WebSocket Server for Live Action Recording
Receives browser actions and broadcasts to Flow Editor instantly
"""
import asyncio
import json
from typing import Set, Dict, Any
from datetime import datetime
import websockets


class RealtimeRecordingServer:
    """WebSocket server for real-time action recording and broadcasting"""
    
    def __init__(self, host: str = "localhost", port: int = 8765):
        self.host = host
        self.port = port
        self.clients: Set = set()
        self.action_history: list = []
        self.is_running = False
        
    async def register(self, websocket):
        """Register new client connection"""
        self.clients.add(websocket)
        print(f"✅ Client connected. Total clients: {len(self.clients)}")
        
        # Send history to new client
        if self.action_history:
            await websocket.send(json.dumps({
                "type": "history",
                "actions": self.action_history
            }))
    
    async def unregister(self, websocket):
        """Unregister client connection"""
        self.clients.discard(websocket)
        print(f"❌ Client disconnected. Total clients: {len(self.clients)}")
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients"""
        if self.clients:
            message_str = json.dumps(message)
            await asyncio.gather(
                *[client.send(message_str) for client in self.clients],
                return_exceptions=True
            )
    
    async def handle_action(self, action_data: Dict[str, Any]):
        """Process incoming action from browser"""
        # Add timestamp if not present
        if 'timestamp' not in action_data:
            action_data['timestamp'] = datetime.now().isoformat()
        
        # Add to history
        self.action_history.append(action_data)
        
        # Broadcast to all clients (including Flow Editor)
        await self.broadcast({
            "type": "action",
            "data": action_data
        })
        
        print(f"📝 Action recorded: {action_data.get('action_type')} - {action_data.get('xpath', 'N/A')}")
    
    async def handler(self, websocket):
        """Handle WebSocket connections"""
        await self.register(websocket)
        
        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    msg_type = data.get("type")
                    
                    if msg_type == "action":
                        # Action from browser recorder
                        await self.handle_action(data.get("data", {}))
                    
                    elif msg_type == "start_recording":
                        # Clear history for new recording
                        self.action_history = []
                        await self.broadcast({
                            "type": "recording_started",
                            "timestamp": datetime.now().isoformat()
                        })
                        print("🔴 Recording started")
                    
                    elif msg_type == "stop_recording":
                        # Recording stopped
                        await self.broadcast({
                            "type": "recording_stopped",
                            "total_actions": len(self.action_history),
                            "timestamp": datetime.now().isoformat()
                        })
                        print(f"⏹️ Recording stopped. Total actions: {len(self.action_history)}")
                    
                    elif msg_type == "clear":
                        # Clear all actions
                        self.action_history = []
                        await self.broadcast({
                            "type": "cleared",
                            "timestamp": datetime.now().isoformat()
                        })
                        print("🗑️ Actions cleared")
                    
                    elif msg_type == "ping":
                        # Health check
                        await websocket.send(json.dumps({
                            "type": "pong",
                            "timestamp": datetime.now().isoformat()
                        }))
                
                except json.JSONDecodeError:
                    print(f"⚠️ Invalid JSON received: {message}")
                except Exception as e:
                    print(f"❌ Error processing message: {e}")
        
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister(websocket)
    
    async def start(self):
        """Start the WebSocket server"""
        self.is_running = True
        async with websockets.serve(self.handler, self.host, self.port):
            print(f"🚀 Real-time Recording Server started on ws://{self.host}:{self.port}")
            print(f"📡 Waiting for connections...")
            await asyncio.Future()  # Run forever
    
    def run(self):
        """Run the server (blocking)"""
        try:
            asyncio.run(self.start())
        except KeyboardInterrupt:
            print("\n⏹️ Server stopped by user")
        except Exception as e:
            print(f"❌ Server error: {e}")


# Global server instance
_server_instance = None


def get_server_instance(host: str = "localhost", port: int = 8765) -> RealtimeRecordingServer:
    """Get or create server instance"""
    global _server_instance
    if _server_instance is None:
        _server_instance = RealtimeRecordingServer(host, port)
    return _server_instance


async def start_server_async(host: str = "localhost", port: int = 8765):
    """Start server asynchronously (for integration with Qt event loop)"""
    server = get_server_instance(host, port)
    await server.start()


if __name__ == "__main__":
    # Run standalone server
    server = RealtimeRecordingServer()
    server.run()
