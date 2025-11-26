"""
Proxy management module for handling proxy servers.

Supports HTTP, HTTPS, SOCKS4, SOCKS5 proxies.
"""

from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Optional, List, Dict, Any
import requests
from datetime import datetime
import urllib3

# Disable SSL warnings for proxy testing
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Try to import SOCKS support for requests
_socks_available = False  # Use lowercase for variable
try:
    import socks  # type: ignore
    from urllib3.contrib.socks import SOCKSProxyManager  # type: ignore
    _socks_available = True
except ImportError:
    print("⚠️ Warning: PySocks not installed. SOCKS proxy testing will be limited.")
    print("   Install it with: pip install pysocks")


class ProxyType(Enum):
    """Supported proxy types."""
    HTTP = "HTTP"
    HTTPS = "HTTPS"
    SOCKS4 = "SOCKS4"
    SOCKS5 = "SOCKS5"


@dataclass
class ProxyInfo:
    """Represents a proxy server configuration for testing."""
    host: str
    port: int
    type: ProxyType
    username: Optional[str] = None
    password: Optional[str] = None
    name: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = True
    last_tested: Optional[str] = None


@dataclass
class Proxy:
    """Represents a proxy server configuration from database."""
    id: Optional[int] = None
    name: str = ""
    host: str = ""
    port: int = 0
    username: Optional[str] = None
    password: Optional[str] = None
    proxy_type: str = "http"  # http, https, socks4, socks5
    country: Optional[str] = None
    city: Optional[str] = None
    is_active: bool = True
    last_checked: Optional[str] = None
    response_time: Optional[float] = None  # in milliseconds
    notes: Optional[str] = None


class ProxyManager:
    """Manager class for proxy operations."""
    
    def __init__(self, db: Optional[Any] = None):
        self.db = db
        self.proxies: List[Proxy] = []
    
    def format_proxy_url(self, proxy: Proxy) -> str:
        """Format proxy configuration as URL string."""
        auth = ""
        if proxy.username and proxy.password:
            auth = f"{proxy.username}:{proxy.password}@"
        
        return f"{proxy.proxy_type}://{auth}{proxy.host}:{proxy.port}"
    
    def parse_proxy_string(self, proxy_str: str) -> Optional[ProxyInfo]:
        """
        Parse proxy string in various formats:
        - IP:PORT
        - IP:PORT:USER:PASS
        - TYPE://IP:PORT
        - TYPE://USER:PASS@IP:PORT
        """
        proxy_str = proxy_str.strip()
        if not proxy_str:
            return None
        
        host = ""
        port = 0
        username = None
        password = None
        proxy_type = ProxyType.HTTP
        
        # Check for protocol
        if "://" in proxy_str:
            protocol, rest = proxy_str.split("://", 1)
            try:
                proxy_type = ProxyType[protocol.upper()]
            except KeyError:
                proxy_type = ProxyType.HTTP
        else:
            rest = proxy_str
        
        # Check for authentication
        if "@" in rest:
            auth, location = rest.rsplit("@", 1)
            if ":" in auth:
                username, password = auth.split(":", 1)
        else:
            location = rest
        
        # Parse location
        parts = location.split(":")
        if len(parts) >= 2:
            host = parts[0]
            try:
                port = int(parts[1])
            except ValueError:
                return None
            
            # Handle IP:PORT:USER:PASS format
            if len(parts) == 4 and not username:
                username = parts[2]
                password = parts[3]
        else:
            return None
        
        return ProxyInfo(
            host=host,
            port=port,
            type=proxy_type,
            username=username,
            password=password
        )
    
    def validate_proxy_format(self, proxy_info: ProxyInfo) -> bool:
        """Validate proxy format."""
        if not proxy_info.host or not proxy_info.port:
            return False
        if proxy_info.port < 1 or proxy_info.port > 65535:
            return False
        return True
    
    def test_proxy(self, proxy_info: ProxyInfo, timeout: int = 10, test_url: str = "http://httpbin.org/ip") -> Dict[str, Any]:
        """
        Test proxy connectivity and speed.
        
        Args:
            proxy_info: Proxy configuration to test
            timeout: Connection timeout in seconds
            test_url: URL to test against (default: httpbin.org)
        
        Returns:
            dict: {"success": bool, "response_time": float, "error": str, "ip": str}
        """
        try:
            # Build proxy URL based on type
            proxy_type_str = proxy_info.type.value.lower()
            
            # Build authentication string
            auth = ""
            if proxy_info.username and proxy_info.password:
                auth = f"{proxy_info.username}:{proxy_info.password}@"
            
            # Special handling for SOCKS proxies
            if proxy_type_str in ['socks4', 'socks5']:
                if not _socks_available:
                    return {
                        "success": False,
                        "response_time": 0,
                        "error": "PySocks not installed. Run: pip install pysocks",
                        "ip": ""
                    }
                
                # Use socks5h for DNS resolution through proxy
                if proxy_type_str == 'socks5':
                    proxy_url = f"socks5h://{auth}{proxy_info.host}:{proxy_info.port}"
                else:
                    proxy_url = f"socks4://{auth}{proxy_info.host}:{proxy_info.port}"
            else:
                # HTTP/HTTPS proxies
                proxy_url = f"{proxy_type_str}://{auth}{proxy_info.host}:{proxy_info.port}"
            
            proxies = {
                "http": proxy_url,
                "https": proxy_url,
            }
            
            print(f"🔍 Testing proxy: {proxy_type_str}://{proxy_info.host}:{proxy_info.port}")
            print(f"   Test URL: {test_url}")
            print(f"   Timeout: {timeout}s")
            
            # Start timing
            start_time = datetime.now()
            
            # Make request through proxy
            response = requests.get(
                test_url,
                proxies=proxies,
                timeout=timeout,
                verify=False  # Skip SSL verification for faster testing
            )
            
            end_time = datetime.now()
            response_time = (end_time - start_time).total_seconds()
            
            # Check response
            if response.status_code == 200:
                # Try to extract IP from response
                detected_ip = ""
                try:
                    data = response.json()
                    detected_ip = data.get('origin', '') or data.get('ip', '')
                except:
                    detected_ip = proxy_info.host
                
                print(f"✅ Proxy working! Response time: {response_time:.2f}s")
                print(f"   Detected IP: {detected_ip}")
                
                return {
                    "success": True,
                    "response_time": response_time,
                    "error": "",
                    "ip": detected_ip
                }
            else:
                error_msg = f"HTTP {response.status_code}: {response.reason}"
                print(f"❌ Proxy failed: {error_msg}")
                return {
                    "success": False,
                    "response_time": 0,
                    "error": error_msg,
                    "ip": ""
                }
        
        except requests.exceptions.ProxyError as e:
            error_msg = f"Proxy connection failed: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "response_time": 0,
                "error": error_msg,
                "ip": ""
            }
        except requests.exceptions.Timeout:
            error_msg = f"Connection timeout after {timeout}s"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "response_time": 0,
                "error": error_msg,
                "ip": ""
            }
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Cannot connect to proxy: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "response_time": 0,
                "error": error_msg,
                "ip": ""
            }
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "response_time": 0,
                "error": error_msg,
                "ip": ""
            }
    
    def get_proxy_dict(self, proxy_info: ProxyInfo) -> Dict[str, str]:
        """Convert ProxyInfo to Selenium-compatible proxy dictionary."""
        auth = ""
        if proxy_info.username and proxy_info.password:
            auth = f"{proxy_info.username}:{proxy_info.password}@"
        
        proxy_type_str = proxy_info.type.value.lower()
        proxy_url = f"{proxy_type_str}://{auth}{proxy_info.host}:{proxy_info.port}"
        
        return {
            "http": proxy_url,
            "https": proxy_url
        }
    
    def get_proxy_info(self, proxy: Proxy) -> Dict[str, Any]:
        """Get information about the proxy (IP, location, etc.)."""
        try:
            proxy_url = self.format_proxy_url(proxy)
            proxies = {
                "http": proxy_url,
                "https": proxy_url,
            }
            
            response = requests.get(
                "https://ipapi.co/json/",
                proxies=proxies,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()  # type: ignore
            return {}
        
        except Exception as e:
            print(f"Error getting proxy info: {e}")
            return {}
