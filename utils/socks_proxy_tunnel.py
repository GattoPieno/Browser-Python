"""
SOCKS5 to HTTP Proxy Tunnel
This module creates a local HTTP proxy that forwards traffic through SOCKS5 proxy.
Solves Chrome's limitation of not supporting SOCKS5 authentication.
"""
import socket
import threading
import time
import select
from typing import Optional, Tuple


class SOCKS5ProxyHandler:
    """HTTP proxy handler that forwards requests through SOCKS5."""
    
    def __init__(self, client_socket, socks_host, socks_port, socks_username, socks_password):
        self.client_socket = client_socket
        self.socks_host = socks_host
        self.socks_port = socks_port
        self.socks_username = socks_username
        self.socks_password = socks_password
    
    def handle(self):
        """Handle incoming request"""
        try:
            print(f"[TUNNEL] New connection from {self.client_socket.getpeername()}")
            
            # Read HTTP request
            request = b""
            self.client_socket.settimeout(10)  # Set timeout for reading initial request
            
            while True:
                try:
                    chunk = self.client_socket.recv(4096)
                    if not chunk:
                        print("[TUNNEL] No data received")
                        break
                    request += chunk
                    
                    # Check if we have complete headers
                    if b"\r\n\r\n" in request:
                        break
                except socket.timeout:
                    print("[TUNNEL] Timeout reading request")
                    break
                except (ConnectionResetError, BrokenPipeError, OSError) as e:
                    print(f"[TUNNEL] Connection error while reading: {e}")
                    return
            
            if not request:
                print("[TUNNEL] Empty request")
                return
            
            # Parse request
            lines = request.split(b"\r\n")
            request_line = lines[0].decode('utf-8', errors='ignore')
            print(f"[TUNNEL] Request: {request_line}")
            
            method, url, _ = request_line.split(" ", 2)
            
            # Reset timeout for actual proxy work
            self.client_socket.settimeout(None)
            
            if method == "CONNECT":
                # HTTPS request
                print(f"[TUNNEL] HTTPS CONNECT to {url}")
                self.handle_connect(url)
            else:
                # HTTP request
                print(f"[TUNNEL] HTTP {method} to {url}")
                self.handle_http(request, url)
        except ConnectionResetError as e:
            print(f"[TUNNEL] Connection reset: {e}")
            # Connection was closed, no need to print traceback
        except Exception as e:
            print(f"[TUNNEL] Error handling request: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Always close the client socket
            try:
                self.client_socket.close()
            except:
                pass
    
    def handle_connect(self, url):
        """Handle CONNECT method for HTTPS tunneling."""
        sock = None
        try:
            print(f"[TUNNEL] Handling CONNECT for {url}")
            # Parse host:port
            if ':' in url:
                host, port = url.split(':')
                port = int(port)
            else:
                host = url
                port = 443
            
            print(f"[TUNNEL] Creating SOCKS5 connection to {host}:{port}")
            # Create SOCKS5 connection
            sock = self.create_socks5_connection(host, port)
            print(f"[TUNNEL] SOCKS5 connected successfully")
            
            # Check if client socket is still connected before sending response
            try:
                # Test if socket is still writable
                self.client_socket.setblocking(False)
                try:
                    # Peek at socket to check if it's still alive
                    self.client_socket.recv(1, socket.MSG_PEEK)
                except BlockingIOError:
                    # Socket is alive but no data available - this is expected
                    pass
                except Exception as e:
                    print(f"[TUNNEL] Client socket check failed: {e}")
                    raise ConnectionResetError("Client disconnected before response could be sent")
                finally:
                    self.client_socket.setblocking(True)
                
                # Send success response to client
                self.client_socket.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
                print(f"[TUNNEL] Sent 200 response, starting forward")
            except (ConnectionResetError, BrokenPipeError, OSError) as e:
                print(f"[TUNNEL] Client disconnected: {e}")
                if sock:
                    sock.close()
                return
            
            # Start bidirectional forwarding
            self.forward_data(self.client_socket, sock)
            
        except ConnectionResetError as e:
            print(f"[TUNNEL] Connection reset: {e}")
            # Client disconnected, just cleanup
            if sock:
                try:
                    sock.close()
                except:
                    pass
        except Exception as e:
            print(f"[TUNNEL] CONNECT error: {e}")
            import traceback
            traceback.print_exc()
            error_msg = f"HTTP/1.1 502 Bad Gateway\r\nContent-Type: text/plain\r\n\r\nProxy Error: {str(e)}\r\n"
            try:
                self.client_socket.sendall(error_msg.encode())
            except:
                pass
            if sock:
                try:
                    sock.close()
                except:
                    pass
    
    def handle_http(self, request, url):
        """Handle regular HTTP request."""
        sock = None
        try:
            print(f"[TUNNEL] Handling HTTP request for {url}")
            # Extract host from headers
            headers = {}
            for line in request.split(b"\r\n")[1:]:
                if b": " in line:
                    key, value = line.split(b": ", 1)
                    headers[key.decode().lower()] = value.decode()
            
            host = headers.get('host', '')
            if not host:
                print("[TUNNEL] No Host header found")
                try:
                    self.client_socket.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
                except (ConnectionResetError, BrokenPipeError, OSError):
                    pass
                return
            
            # Parse host:port
            if ':' in host:
                host_name, port = host.split(':')
                port = int(port)
            else:
                host_name = host
                port = 80
            
            print(f"[TUNNEL] Creating SOCKS5 connection to {host_name}:{port}")
            # Create SOCKS5 connection
            sock = self.create_socks5_connection(host_name, port)
            print(f"[TUNNEL] SOCKS5 connected, forwarding request")
            
            # Forward request
            sock.sendall(request)
            print(f"[TUNNEL] Request sent, forwarding response")
            
            # Forward response
            self.forward_data(self.client_socket, sock)
        except ConnectionResetError as e:
            print(f"[TUNNEL] Connection reset during HTTP: {e}")
            # Client disconnected, just cleanup
            if sock:
                try:
                    sock.close()
                except:
                    pass
        except Exception as e:
            print(f"[TUNNEL] HTTP error: {e}")
            import traceback
            traceback.print_exc()
            error_msg = f"HTTP/1.1 502 Bad Gateway\r\nContent-Type: text/plain\r\n\r\nProxy Error: {str(e)}\r\n"
            try:
                self.client_socket.sendall(error_msg.encode())
            except (ConnectionResetError, BrokenPipeError, OSError):
                pass
            if sock:
                try:
                    sock.close()
                except:
                    pass
    
    def create_socks5_connection(self, target_host, target_port):
        """Create connection through SOCKS5 proxy."""
        import socks as socks_module
        
        print(f"[TUNNEL] Connecting to SOCKS5 proxy {self.socks_host}:{self.socks_port}")
        sock = socks_module.socksocket()
        sock.set_proxy(
            socks_module.SOCKS5,
            self.socks_host,
            self.socks_port,
            username=self.socks_username,
            password=self.socks_password
        )
        sock.settimeout(30)
        print(f"[TUNNEL] Connecting to target {target_host}:{target_port} through SOCKS5")
        sock.connect((target_host, target_port))
        print(f"[TUNNEL] SOCKS5 connection established")
        return sock
    
    def forward_data(self, client, target):
        """Forward data between client and target."""
        import select
        
        print("[TUNNEL] Starting bidirectional forwarding")
        sockets = [client, target]
        timeout = 60
        
        try:
            while True:
                ready, _, error = select.select(sockets, [], sockets, timeout)
                
                if error:
                    # Socket error - just cleanup silently
                    break
                
                if not ready:
                    # Timeout - connection idle too long
                    break
                
                for sock in ready:
                    try:
                        data = sock.recv(8192)
                        if not data:
                            # Connection closed normally
                            print(f"[TUNNEL] Connection closed by {'client' if sock == client else 'target'}")
                            return
                        
                        # Forward to the other socket
                        other = target if sock == client else client
                        other.sendall(data)
                        print(f"[TUNNEL] Forwarded {len(data)} bytes from {'client' if sock == client else 'target'}")
                    except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError) as e:
                        # Connection interrupted - this is normal, just cleanup silently
                        # These are common network errors, no need to print
                        return
                    except OSError as e:
                        # Check for Windows error codes 10053 (connection aborted) or 10054 (connection reset)
                        if hasattr(e, 'winerror') and e.winerror in (10053, 10054):
                            # Silently handle these common Windows network errors
                            return
                        print(f"[TUNNEL] OS error: {e}")
                        return
                    except Exception as e:
                        print(f"[TUNNEL] Forward error: {e}")
                        return
        finally:
            print("[TUNNEL] Closing sockets")
            try:
                client.close()
            except:
                pass
            try:
                target.close()
            except:
                pass


class SOCKS5Tunnel:
    """Manager for SOCKS5 to HTTP proxy tunnel."""
    
    def __init__(
        self,
        socks_host: str,
        socks_port: int,
        socks_username: Optional[str] = None,
        socks_password: Optional[str] = None,
        local_port: int = 0
    ):
        self.socks_host = socks_host
        self.socks_port = socks_port
        self.socks_username = socks_username
        self.socks_password = socks_password
        self.local_port = local_port or self._find_free_port()
        self.server_socket: Optional[socket.socket] = None
        self.running = False
        self.thread: Optional[threading.Thread] = None
    
    def _find_free_port(self) -> int:
        """Find an available port."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('127.0.0.1', 0))
            s.listen(1)
            port = s.getsockname()[1]
        return port
    
    def _accept_connections(self):
        """Accept and handle incoming connections."""
        print("[TUNNEL] Accept thread started")
        while self.running:
            try:
                self.server_socket.settimeout(1)
                try:
                    client_socket, addr = self.server_socket.accept()
                    print(f"[TUNNEL] Accepted connection from {addr}")
                    # Handle in new thread
                    handler = SOCKS5ProxyHandler(
                        client_socket,
                        self.socks_host,
                        self.socks_port,
                        self.socks_username,
                        self.socks_password
                    )
                    t = threading.Thread(target=handler.handle, daemon=True)
                    t.start()
                    print(f"[TUNNEL] Started handler thread for {addr}")
                except socket.timeout:
                    continue
            except Exception as e:
                if self.running:
                    print(f"[TUNNEL] Accept error: {e}")
                break
        print("[TUNNEL] Accept thread stopped")
    
    def start(self) -> Tuple[str, int]:
        """Start the tunnel server.
        
        Returns:
            Tuple of (host, port) for the local HTTP proxy
        """
        if self.running:
            return ('127.0.0.1', self.local_port)
        
        # Create server socket
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('127.0.0.1', self.local_port))
        self.server_socket.listen(5)
        
        self.running = True
        
        # Start accept thread
        self.thread = threading.Thread(target=self._accept_connections, daemon=True)
        self.thread.start()
        
        print(f"🔄 SOCKS5 Tunnel started: 127.0.0.1:{self.local_port} → {self.socks_host}:{self.socks_port}")
        
        # Give server a moment to start
        time.sleep(0.2)
        
        return ('127.0.0.1', self.local_port)
    
    def stop(self):
        """Stop the tunnel server."""
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
            self.server_socket = None
        print(f"🛑 SOCKS5 Tunnel stopped")
    
    def get_http_proxy_url(self) -> str:
        """Get the HTTP proxy URL for Chrome."""
        return f"http://127.0.0.1:{self.local_port}"
    
    def __del__(self):
        """Cleanup on deletion."""
        self.stop()
