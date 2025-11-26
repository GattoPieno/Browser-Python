"""
============================================================================
Anti-IP-Leak Module
============================================================================
Purpose: Comprehensive IP leak prevention system for antidetect browser
         Combines firewall-level UDP blocking with JavaScript WebRTC filtering

Features:
1. Auto-detect proxy IP from profile configuration
2. Load and inject WebRTC protection JavaScript
3. Execute PowerShell script to block UDP at firewall level
4. Inject scripts into Chrome before any page loads (CDP)
5. Fallback to direct execution if CDP fails

Usage:
    from utils.anti_ip_leak import AntiIPLeakProtection
    
    # Initialize protection
    protection = AntiIPLeakProtection()
    
    # Enable firewall-level UDP blocking (requires admin)
    protection.enable_udp_blocking()
    
    # Inject WebRTC protection into browser
    protection.inject_webrtc_protection(driver, proxy_ip="46.203.77.156")
    
    # Disable UDP blocking when done
    protection.disable_udp_blocking()

============================================================================
"""

import re
import subprocess
from typing import Optional, Dict, Any
from pathlib import Path
from selenium.webdriver.remote.webdriver import WebDriver


class AntiIPLeakProtection:
    """Comprehensive IP leak prevention system."""
    
    def __init__(self):
        """Initialize Anti-IP-Leak protection module."""
        self.base_dir = Path(__file__).parent.parent
        self.scripts_dir = self.base_dir / "scripts"
        self.udp_block_script = self.scripts_dir / "block_udp.ps1"
        self.webrtc_js_file = self.scripts_dir / "webrtc_protection.js"
        self._udp_blocking_enabled = False
        
    def extract_proxy_ip(self, proxy_string: Optional[str]) -> Optional[str]:
        """
        Extract IP address from proxy string.
        
        Args:
            proxy_string: Proxy in format "protocol://user:pass@ip:port"
        
        Returns:
            IP address or None if not found
        
        Examples:
            >>> extract_proxy_ip("socks5://user:pass@46.203.77.156:45757")
            '46.203.77.156'
            >>> extract_proxy_ip("http://192.168.1.1:8080")
            '192.168.1.1'
        """
        if not proxy_string:
            return None
            
        # Regex to match IPv4 address
        ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', proxy_string)
        if ip_match:
            ip = ip_match.group(1)
            print(f"🔍 Extracted proxy IP: {ip} from {proxy_string}")
            return ip
        
        print(f"⚠️ Could not extract IP from proxy string: {proxy_string}")
        return None
    
    def load_webrtc_protection_script(self, proxy_ip: str = "0.0.0.0") -> str:
        """
        Load WebRTC protection JavaScript from file and inject proxy IP.
        
        Args:
            proxy_ip: Proxy IP address to use instead of real IP
        
        Returns:
            JavaScript code with proxy IP injected
        
        Raises:
            FileNotFoundError: If webrtc_protection.js not found
        """
        if not self.webrtc_js_file.exists():
            raise FileNotFoundError(
                f"WebRTC protection script not found: {self.webrtc_js_file}"
            )
        
        print(f"📂 Loading WebRTC protection script: {self.webrtc_js_file}")
        
        # Read JavaScript template
        with open(self.webrtc_js_file, 'r', encoding='utf-8') as f:
            js_template = f.read()
        
        # Replace {{PROXY_IP}} placeholder with actual proxy IP
        js_code = js_template.replace('{{PROXY_IP}}', proxy_ip)
        
        print(f"🔒 WebRTC protection script ready (proxy IP: {proxy_ip})")
        return js_code
    
    def inject_webrtc_protection(
        self, 
        driver: WebDriver, 
        proxy_ip: Optional[str] = None,
        proxy_string: Optional[str] = None
    ) -> bool:
        """
        Inject WebRTC protection JavaScript into browser.
        
        This method tries to inject the script using Chrome DevTools Protocol (CDP)
        via Page.addScriptToEvaluateOnNewDocument, which ensures the script runs
        BEFORE any page content loads. If CDP fails, it falls back to direct execution.
        
        Args:
            driver: Selenium WebDriver instance
            proxy_ip: Proxy IP address (optional, will be extracted from proxy_string)
            proxy_string: Full proxy string to extract IP from
        
        Returns:
            True if injection successful, False otherwise
        """
        # Extract IP from proxy_string if not provided
        if not proxy_ip and proxy_string:
            proxy_ip = self.extract_proxy_ip(proxy_string)
        
        # Use fallback IP if still not available
        if not proxy_ip:
            proxy_ip = "0.0.0.0"
            print("⚠️ No proxy IP available, using fallback: 0.0.0.0")
        
        try:
            # Load JavaScript code
            js_code = self.load_webrtc_protection_script(proxy_ip)
            
            # Try CDP injection first (runs before page load)
            try:
                driver.execute_cdp_cmd(  # type: ignore
                    "Page.addScriptToEvaluateOnNewDocument",
                    {"source": js_code}
                )
                print("✅ WebRTC protection injected via CDP (runs on every page)")
                return True
            except Exception as cdp_error:
                print(f"⚠️ CDP injection failed: {cdp_error}")
                
                # Fallback: Direct execution (only affects current page)
                try:
                    driver.execute_script(js_code)  # type: ignore
                    print("✅ WebRTC protection injected via execute_script (current page only)")
                    return True
                except Exception as exec_error:
                    print(f"❌ Direct execution also failed: {exec_error}")
                    return False
                    
        except FileNotFoundError as e:
            print(f"❌ WebRTC protection script not found: {e}")
            return False
        except Exception as e:
            print(f"❌ Failed to inject WebRTC protection: {e}")
            return False
    
    def enable_udp_blocking(self, chrome_path: Optional[str] = None, silent: bool = False) -> bool:
        """
        Enable UDP blocking at Windows Firewall level.
        
        This creates firewall rules to block all UDP traffic for Chrome,
        preventing WebRTC from leaking IP via STUN/TURN servers.
        
        Args:
            chrome_path: Path to chrome.exe (auto-detected if not provided)
            silent: Suppress PowerShell output
        
        Returns:
            True if successful, False otherwise
        
        Note:
            Requires Administrator privileges!
        """
        if not self.udp_block_script.exists():
            print(f"❌ UDP blocking script not found: {self.udp_block_script}")
            return False
        
        print("🔒 Enabling UDP blocking at firewall level...")
        print("⚠️ This requires Administrator privileges!")
        
        try:
            # Build PowerShell command
            cmd = ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", str(self.udp_block_script)]
            
            if chrome_path:
                cmd.extend(["-ChromePath", chrome_path])
            
            if silent:
                cmd.append("-Silent")
            
            # Execute PowerShell script
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                print("✅ UDP blocking enabled successfully!")
                if not silent and result.stdout:
                    print(result.stdout)
                self._udp_blocking_enabled = True
                return True
            else:
                print(f"❌ Failed to enable UDP blocking (exit code: {result.returncode})")
                if result.stderr:
                    print(f"Error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ PowerShell script timed out after 30 seconds")
            return False
        except Exception as e:
            print(f"❌ Failed to execute PowerShell script: {e}")
            return False
    
    def disable_udp_blocking(self, silent: bool = False) -> bool:
        """
        Disable UDP blocking (remove firewall rules).
        
        Args:
            silent: Suppress PowerShell output
        
        Returns:
            True if successful, False otherwise
        """
        if not self.udp_block_script.exists():
            print(f"❌ UDP blocking script not found: {self.udp_block_script}")
            return False
        
        print("🗑️ Disabling UDP blocking...")
        
        try:
            cmd = [
                "powershell.exe", 
                "-ExecutionPolicy", "Bypass", 
                "-File", str(self.udp_block_script),
                "-Remove"
            ]
            
            if silent:
                cmd.append("-Silent")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                print("✅ UDP blocking disabled successfully!")
                if not silent and result.stdout:
                    print(result.stdout)
                self._udp_blocking_enabled = False
                return True
            else:
                print(f"❌ Failed to disable UDP blocking (exit code: {result.returncode})")
                if result.stderr:
                    print(f"Error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ PowerShell script timed out after 30 seconds")
            return False
        except Exception as e:
            print(f"❌ Failed to execute PowerShell script: {e}")
            return False
    
    def is_udp_blocking_enabled(self) -> bool:
        """Check if UDP blocking is currently enabled."""
        return self._udp_blocking_enabled
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current status of Anti-IP-Leak protection.
        
        Returns:
            Dictionary with status information
        """
        return {
            "udp_blocking_enabled": self._udp_blocking_enabled,
            "webrtc_script_available": self.webrtc_js_file.exists(),
            "udp_block_script_available": self.udp_block_script.exists(),
            "scripts_directory": str(self.scripts_dir)
        }


# Example usage
if __name__ == "__main__":
    # Test the module
    protection = AntiIPLeakProtection()
    
    print("\n🔍 Anti-IP-Leak Protection Status:")
    print("=" * 60)
    status = protection.get_status()
    for key, value in status.items():
        print(f"{key}: {value}")
    
    print("\n📋 Testing IP extraction:")
    test_proxies = [
        "socks5://user:pass@46.203.77.156:45757",
        "http://192.168.1.1:8080",
        "https://proxy.example.com:3128"
    ]
    for proxy in test_proxies:
        ip = protection.extract_proxy_ip(proxy)
        print(f"  {proxy} → {ip}")
