"""
PyQt6 Integration for FastAPI Server
Runs FastAPI server in background thread without blocking GUI
"""
import threading
import time
from PyQt6.QtCore import QObject, pyqtSignal, QThread
import logging

logger = logging.getLogger(__name__)


class FastAPIServerThread(QThread):
    """Thread for running FastAPI server"""
    
    server_started = pyqtSignal(str, int)  # host, port
    server_stopped = pyqtSignal()
    error_occurred = pyqtSignal(str)
    
    def __init__(self, host: str = "127.0.0.1", port: int = 8000):
        super().__init__()
        self.host = host
        self.port = port
        self.should_run = True
        
    def run(self):
        """Run FastAPI server"""
        try:
            from automation.fastapi_server import run_server
            
            logger.info(f"🚀 Starting FastAPI server on {self.host}:{self.port}")
            self.server_started.emit(self.host, self.port)
            
            # Run server (blocking)
            run_server(self.host, self.port)
            
        except Exception as e:
            error_msg = f"Failed to start server: {e}"
            logger.error(f"❌ {error_msg}")
            self.error_occurred.emit(error_msg)
        finally:
            self.server_stopped.emit()
    
    def stop(self):
        """Stop the server"""
        self.should_run = False
        self.quit()
        self.wait()


class FastAPIServerManager(QObject):
    """
    Manages FastAPI server lifecycle in PyQt6 application
    """
    
    server_status_changed = pyqtSignal(bool)  # is_running
    
    def __init__(self, host: str = "127.0.0.1", port: int = 8000):
        super().__init__()
        self.host = host
        self.port = port
        self.server_thread = None
        self.is_running = False
        
    def start_server(self) -> bool:
        """Start FastAPI server in background thread"""
        if self.is_running:
            logger.warning("⚠️ Server already running")
            return False
        
        try:
            self.server_thread = FastAPIServerThread(self.host, self.port)
            
            # Connect signals
            self.server_thread.server_started.connect(self._on_server_started)
            self.server_thread.server_stopped.connect(self._on_server_stopped)
            self.server_thread.error_occurred.connect(self._on_server_error)
            
            # Start thread
            self.server_thread.start()
            
            logger.info("✅ Server thread started")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to start server thread: {e}")
            return False
    
    def stop_server(self):
        """Stop FastAPI server"""
        if not self.is_running or not self.server_thread:
            logger.warning("⚠️ Server not running")
            return
        
        try:
            logger.info("⏹️ Stopping server...")
            self.server_thread.stop()
            self.is_running = False
            self.server_status_changed.emit(False)
            logger.info("✅ Server stopped")
            
        except Exception as e:
            logger.error(f"❌ Error stopping server: {e}")
    
    def _on_server_started(self, host: str, port: int):
        """Handle server started"""
        self.is_running = True
        self.server_status_changed.emit(True)
        logger.info(f"✅ FastAPI server running on ws://{host}:{port}/ws")
    
    def _on_server_stopped(self):
        """Handle server stopped"""
        self.is_running = False
        self.server_status_changed.emit(False)
        logger.info("⏹️ FastAPI server stopped")
    
    def _on_server_error(self, error_msg: str):
        """Handle server error"""
        logger.error(f"❌ Server error: {error_msg}")
        self.is_running = False
        self.server_status_changed.emit(False)
    
    def get_websocket_url(self) -> str:
        """Get WebSocket URL"""
        return f"ws://{self.host}:{self.port}/ws"
    
    def get_health_url(self) -> str:
        """Get health check URL"""
        return f"http://{self.host}:{self.port}/"


# Alternative: Run server in daemon thread (simpler but less control)
def start_fastapi_in_daemon(host: str = "127.0.0.1", port: int = 8000):
    """
    Start FastAPI server in daemon thread (simple approach)
    Server will automatically stop when main app exits
    """
    def run():
        from automation.fastapi_server import run_server
        run_server(host, port)
    
    server_thread = threading.Thread(target=run, daemon=True)
    server_thread.start()
    
    # Give server time to start
    time.sleep(1)
    
    logger.info(f"✅ FastAPI server started in daemon thread")
    logger.info(f"🌐 WebSocket URL: ws://{host}:{port}/ws")
    
    return server_thread


# Global server manager instance
_server_manager: FastAPIServerManager | None = None


def get_server_manager(host: str = "127.0.0.1", port: int = 8000) -> FastAPIServerManager:
    """Get or create server manager"""
    global _server_manager
    if _server_manager is None:
        _server_manager = FastAPIServerManager(host, port)
    return _server_manager
