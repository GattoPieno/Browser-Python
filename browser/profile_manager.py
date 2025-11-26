"""
Browser profile and manager classes.

This module provides classes for representing a browser profile and for
launching a Selenium-controlled Chrome instance using undetected-
chromedriver. Each profile encapsulates its own user-data directory and
fingerprint configuration. The BrowserManager handles construction of
Chrome options, proxy configuration, fingerprint spoofing via CDP
commands and JavaScript injection.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from typing import Optional, List, Any

try:
    import undetected_chromedriver as uc  # type: ignore
except ModuleNotFoundError as exc:
    raise ModuleNotFoundError(
        "Missing dependency 'undetected-chromedriver'.\n"
        "Install it into the project's virtualenv and re-run:\n\n"
        "  cd \"C:\\Users\\Dell\\Downloads\\antidetect_browser\"\n"
        "  & .venv\\Scripts\\pip.exe install undetected-chromedriver\n\n"
        "Or install all requirements if provided:\n"
        "  & .venv\\Scripts\\pip.exe install -r requirements.txt\n"
    ) from exc
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver

# Import Anti-IP-Leak protection module
from utils.anti_ip_leak import AntiIPLeakProtection

from database.db import Profile
from utils import fingerprint


# Base directory where user profile data (cookies, cache, etc.) will be stored
PROFILES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "profiles")


def _ensure_profiles_dir_exists() -> None:
    """Create the profiles directory if it does not already exist."""
    os.makedirs(PROFILES_DIR, exist_ok=True)


@dataclass
class BrowserProfileWrapper:
    """Wrapper around the database Profile to manage file system paths."""

    profile: Profile

    def user_data_dir(self) -> str:
        """
        Compute a directory path under PROFILES_DIR that will hold
        persistent browser data for this profile.

        The directory name is derived from the profile's id and name
        to avoid conflicts. If the directory does not exist it is
        created on demand.
        """
        safe_name = f"{self.profile.id}_{self.profile.name.replace(' ', '_')}"
        path = os.path.join(PROFILES_DIR, safe_name)
        os.makedirs(path, exist_ok=True)
        return path

    def clear_data(self) -> None:
        """Remove the user data directory for this profile."""
        path = self.user_data_dir()
        if os.path.exists(path):
            shutil.rmtree(path)


class BrowserManager:
    """
    High-level controller for launching and managing undetected Chrome
    instances with fingerprint spoofing based on stored profiles.
    """

    def __init__(self) -> None:
        _ensure_profiles_dir_exists()
        self._proxy_auth_extension_dir: Optional[str] = None
        self._socks_tunnel: Optional[Any] = None  # SOCKS5 tunnel instance
        self.recorder = None  # Will be set by MainWindow if recording is active

    def launch_profile(self, profile: Profile) -> WebDriver:
        """
        Launch a Chrome instance configured for the given profile.

        :param profile: The profile configuration retrieved from the database.
        :returns: A running Selenium WebDriver instance.
        """
        # Wrap the profile to compute file system paths
        wrapped = BrowserProfileWrapper(profile)

        # Construct Chrome options
        options = Options()
        options.add_argument("--no-first-run")  # type: ignore
        options.add_argument("--no-default-browser-check")  # type: ignore
        # Don't disable extensions yet - we may need proxy auth extension
        options.add_argument(f"--user-data-dir={wrapped.user_data_dir()}")  # type: ignore
        options.add_argument(f"--window-size={profile.resolution_width},{profile.resolution_height}")  # type: ignore
        # Set custom user agent
        if profile.user_agent:
            options.add_argument(f"--user-agent={profile.user_agent}")  # type: ignore
        
        # Proxy configuration - support both proxy_id and manual proxy string
        proxy_string = None
        proxy_warning = None
        proxy_username = None
        proxy_password = None
        proxy_needs_auth = False
        
        if hasattr(profile, 'proxy_id') and profile.proxy_id:
            # Get proxy from database
            try:
                from database.db import Database
                db = Database()
                proxy_data = db.get_proxy(profile.proxy_id)
                if proxy_data:
                    # Check if proxy is active
                    if not proxy_data.get('is_active', 1):
                        proxy_warning = f"⚠️ Proxy '{proxy_data['name']}' is marked as inactive. Launching without proxy."
                        print(proxy_warning)
                    else:
                        # Format: type://host:port or type://username:password@host:port
                        proxy_type = proxy_data.get('proxy_type', 'http').lower()
                        host = str(proxy_data.get('host', '')).strip()
                        port = str(proxy_data.get('port', '')).strip()
                        username = str(proxy_data.get('username', '') or '').strip()
                        password = str(proxy_data.get('password', '') or '').strip()
                        
                        # Validate host and port
                        if not host or not port:
                            proxy_warning = f"⚠️ Invalid proxy configuration (missing host/port). Launching without proxy."
                            print(proxy_warning)
                        else:
                            # Store credentials separately for extension
                            if username and password:
                                proxy_username = username
                                proxy_password = password
                                proxy_needs_auth = True
                            
                            # Build proxy string (without credentials in URL for SOCKS)
                            if proxy_type.startswith('socks'):
                                # SOCKS doesn't support auth in URL
                                proxy_string = f"{proxy_type}://{host}:{port}"
                            else:
                                # HTTP/HTTPS can have auth in URL
                                if username and password:
                                    proxy_string = f"{proxy_type}://{username}:{password}@{host}:{port}"
                                else:
                                    proxy_string = f"{proxy_type}://{host}:{port}"
                            
                            auth_info = f" (with auth: {username})" if username else ""
                            print(f"✅ Using proxy: {proxy_type}://{host}:{port}{auth_info}")
                else:
                    proxy_warning = f"⚠️ Proxy ID {profile.proxy_id} not found in database. Launching without proxy."
                    print(proxy_warning)
            except Exception as e:
                proxy_warning = f"⚠️ Could not load proxy from database: {e}. Launching without proxy."
                print(proxy_warning)
        
        # Fallback to manual proxy string
        if not proxy_string and profile.proxy:
            proxy_str = profile.proxy.strip()
            if proxy_str:
                # Basic validation - check if it looks like a valid proxy format
                if '://' in proxy_str or ':' in proxy_str:
                    # Try to extract credentials from manual proxy string
                    import re
                    match = re.search(r'(https?|socks[45])://(?:([^:]+):([^@]+)@)?([^:]+):(\d+)', proxy_str)
                    if match:
                        proto, username, password, host, port = match.groups()
                        if username and password:
                            proxy_username = username
                            proxy_password = password
                            proxy_needs_auth = True
                            # For SOCKS, remove auth from URL
                            if proto.startswith('socks'):
                                proxy_string = f"{proto}://{host}:{port}"
                            else:
                                proxy_string = proxy_str
                        else:
                            proxy_string = proxy_str
                        print(f"✅ Using manual proxy: {proto}://{host}:{port}")
                    else:
                        proxy_string = proxy_str
                        print(f"✅ Using manual proxy: {proxy_str}")
                else:
                    proxy_warning = f"⚠️ Invalid proxy format: {proxy_str}. Launching without proxy."
                    print(proxy_warning)
        
        # Apply proxy if available and valid
        if proxy_string:
            try:
                # Check if this is a SOCKS5 proxy
                is_socks5 = proxy_string.startswith('socks5://') or proxy_string.startswith('socks4://')
                
                if is_socks5 and proxy_needs_auth and proxy_username and proxy_password:
                    # SOCKS5 with authentication - use local HTTP tunnel
                    print(f"🔄 SOCKS5 proxy with authentication detected")
                    print(f"   Creating local HTTP tunnel for SOCKS5...")
                    
                    from utils.socks_proxy_tunnel import SOCKS5Tunnel
                    import re
                    
                    # Extract SOCKS host and port
                    match = re.search(r'socks[45]://([^:]+):(\d+)', proxy_string)
                    if match:
                        socks_host, socks_port = match.groups()
                        
                        # Create and start tunnel
                        self._socks_tunnel = SOCKS5Tunnel(
                            socks_host=socks_host,
                            socks_port=int(socks_port),
                            socks_username=proxy_username,
                            socks_password=proxy_password
                        )
                        
                        local_host, local_port = self._socks_tunnel.start()
                        
                        # Use local HTTP proxy instead
                        proxy_string = f"http://{local_host}:{local_port}"
                        print(f"✅ SOCKS5 tunnel ready: {local_host}:{local_port}")
                        print(f"   Chrome will connect via HTTP → Tunnel → SOCKS5")
                    else:
                        print(f"⚠️ Could not parse SOCKS5 proxy URL")
                
                elif proxy_needs_auth and proxy_username and proxy_password and not is_socks5:
                    # HTTP/HTTPS proxy with authentication - use extension
                    print(f"🔐 HTTP proxy requires authentication. Loading proxy auth extension...")
                    from utils.proxy_auth_extension import create_proxy_auth_extension
                    
                    # Create temporary extension with embedded credentials
                    self._proxy_auth_extension_dir = create_proxy_auth_extension(
                        proxy_username,
                        proxy_password
                    )
                    
                    # Load the extension
                    options.add_argument(f"--load-extension={self._proxy_auth_extension_dir}")  # type: ignore
                    print(f"✅ Proxy auth extension loaded for user: {proxy_username}")
                
                # Set proxy server
                options.add_argument(f"--proxy-server={proxy_string}")  # type: ignore
                print(f"✅ Applied proxy server: {proxy_string}")
                
            except Exception as e:
                import traceback
                print(f"⚠️ Failed to set proxy: {e}")
                traceback.print_exc()
                print("   Launching without proxy.")
                proxy_string = None
        
        # If no proxy configured, mention it
        if not proxy_string and not proxy_warning:
            print(f"ℹ️ No proxy configured for profile '{profile.name}'. Launching with direct connection.")
            
        # 🔐 ENHANCED WebRTC PROTECTION - Force WebRTC to use proxy only
        # Strategy: Keep WebRTC enabled but force it to use ONLY proxy IP
        if profile.disable_webrtc:
            # CRITICAL: disable_non_proxied_udp is the STRONGEST setting
            options.add_argument("--force-webrtc-ip-handling-policy=disable_non_proxied_udp")  # type: ignore
            options.add_argument("--enforce-webrtc-ip-permission-check")  # type: ignore
            # Disable mDNS to prevent local IP exposure via command line argument
            options.add_argument("--disable-features=WebRtcHideLocalIpsWithMdns")  # type: ignore
            print("🔒 WebRTC protection: STRONGEST - disable_non_proxied_udp + mDNS disabled")
        
        # Suppress logs
        options.add_argument("--log-level=3")  # type: ignore

        # Launch undetected Chrome - let it auto-detect Chrome location
        driver = uc.Chrome(options=options, use_subprocess=True)
        
        # 🔐 CRITICAL: Apply WebRTC Network Policy via CDP BEFORE any page loads
        if profile.disable_webrtc:
            try:
                # Set WebRTC IP handling policy to disable non-proxied UDP
                # This prevents WebRTC from using real IP
                driver.execute_cdp_cmd('Network.enable', {})  # type: ignore
                driver.execute_cdp_cmd('Network.setBlockedURLs', {  # type: ignore
                    'urls': ['*stun*', '*turn*']  # Block STUN/TURN servers
                })
                print("🔒 CDP: Blocked STUN/TURN servers via Network API")
            except Exception as e:
                print(f"⚠️ CDP Network blocking failed: {e}")
        
        # Apply CDP commands for timezone and geolocation
        self._apply_emulation_settings(driver, profile)
        # Inject fingerprint spoofing scripts (including WebRTC protection)
        # Pass proxy IP to injection method for WebRTC fake IP
        proxy_ip = None
        if proxy_string:
            # Extract IP from proxy string
            import re
            ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', proxy_string)
            if ip_match:
                proxy_ip = ip_match.group(1)
        self._inject_fingerprinting(driver, profile, proxy_ip)
        
        # Inject automation recorder script if recording is active
        if self.recorder and hasattr(self.recorder, 'recording') and self.recorder.recording:
            try:
                recorder_script = self.recorder.inject_recorder_script()
                driver.execute_script(recorder_script)  # type: ignore
                print("🎬 Automation recorder script injected into browser")
            except Exception as e:
                print(f"⚠️ Failed to inject recorder script: {e}")
        
        return driver

    def _apply_emulation_settings(self, driver: WebDriver, profile: Profile) -> None:
        """Set timezone and geolocation overrides using Chrome DevTools Protocol."""
        # Timezone override
        if profile.timezone:
            try:
                driver.execute_cdp_cmd(  # type: ignore
                    "Emulation.setTimezoneOverride",
                    {"timezoneId": profile.timezone},
                )
            except Exception:
                pass  # ignore if unsupported
        # Geolocation override
        if profile.latitude is not None and profile.longitude is not None:  # type: ignore
            try:
                driver.execute_cdp_cmd(  # type: ignore
                    "Emulation.setGeolocationOverride",
                    {
                        "latitude": profile.latitude,
                        "longitude": profile.longitude,
                        "accuracy": 100,
                    },
                )
            except Exception:
                pass

    def _inject_fingerprinting(self, driver: WebDriver, profile: Profile, proxy_ip: Optional[str] = None) -> None:
        """
        Register JavaScript to be evaluated on every new document to spoof
        fingerprinting features. This includes canvas noise, WebGL vendor
        and renderer, audio fingerprint, WebRTC protection and hardware
        concurrency.
        
        Args:
            driver: WebDriver instance
            profile: Profile configuration
            proxy_ip: Proxy IP address to use in WebRTC protection
        """
        # Combine scripts into a single string for efficiency
        scripts: List[str] = []
        
        # Load metadata if available
        metadata: dict[str, Any]
        if hasattr(profile, 'meta') and profile.meta:
            import json
            try:
                loaded_metadata: Any = json.loads(profile.meta)
                if isinstance(loaded_metadata, dict):
                    metadata = loaded_metadata  # type: ignore[assignment]
                else:
                    metadata = {}
            except (json.JSONDecodeError, TypeError) as e:
                print(f"⚠️ Failed to parse metadata JSON: {e}")
                metadata = {}
        else:
            metadata = {}
        
        # Apply advanced settings from metadata
        if metadata:
            # Platform override
            platform_value = str(metadata.get('platform', 'Win32'))
            scripts.append(
                f"(() => {{\n"
                f" Object.defineProperty(navigator, 'platform', {{\n"
                f"   get: () => '{platform_value}'\n"
                f" }});\n"
                f" }})();"
            )
            
            # Languages override
            languages_value = metadata.get('languages', 'en-US,en;q=0.9')
            scripts.append(
                f"(() => {{\n"
                f" Object.defineProperty(navigator, 'languages', {{\n"
                f"   get: () => ['{languages_value}'.split(',')[0]]\n"
                f" }});\n"
                f" Object.defineProperty(navigator, 'language', {{\n"
                f"   get: () => '{languages_value}'.split(',')[0]\n"
                f" }});\n"
                f" }})();"
            )
            
            # Do Not Track override
            dnt_value = metadata.get('do_not_track', '0')
            if dnt_value != 'null':
                scripts.append(
                    f"(() => {{\n"
                    f" Object.defineProperty(navigator, 'doNotTrack', {{\n"
                    f"   get: () => '{dnt_value}'\n"
                    f" }});\n"
                    f" }})();"
                )
            
            # Device Memory override
            device_memory = metadata.get('device_memory', 8)
            scripts.append(
                f"(() => {{\n"
                f" Object.defineProperty(navigator, 'deviceMemory', {{\n"
                f"   get: () => {device_memory}\n"
                f" }});\n"
                f" }})();"
            )
            
            # Color Depth override
            color_depth = metadata.get('color_depth', 24)
            scripts.append(
                f"(() => {{\n"
                f" Object.defineProperty(window.screen, 'colorDepth', {{\n"
                f"   get: () => {color_depth}\n"
                f" }});\n"
                f" Object.defineProperty(window.screen, 'pixelDepth', {{\n"
                f"   get: () => {color_depth}\n"
                f" }});\n"
                f" }})();"
            )
            
            # Pixel Ratio override
            pixel_ratio = metadata.get('pixel_ratio', 1.0)
            scripts.append(
                f"(() => {{\n"
                f" Object.defineProperty(window, 'devicePixelRatio', {{\n"
                f"   get: () => {pixel_ratio}\n"
                f" }});\n"
                f" }})();"
            )
            
            print(f"✅ Applied metadata overrides: platform={platform_value}, languages={languages_value}, DNT={dnt_value}, RAM={device_memory}GB, color={color_depth}bit, ratio={pixel_ratio}")
        
        # 🔐 CRITICAL: WebRTC IP Leak Prevention (MUST BE FIRST)
        # Use new Anti-IP-Leak module for WebRTC protection
        if profile.disable_webrtc:
            try:
                # Initialize Anti-IP-Leak protection
                protection = AntiIPLeakProtection()
                
                # Extract proxy IP if not provided
                if not proxy_ip:
                    proxy_ip = protection.extract_proxy_ip(profile.proxy) or "0.0.0.0"
                
                # Load WebRTC protection script from external JS file
                webrtc_script = protection.load_webrtc_protection_script(proxy_ip)
                scripts.append(webrtc_script)
                print(f"🔒 WebRTC protection loaded from module (proxy IP: {proxy_ip})")
                
            except Exception as e:
                print(f"⚠️ Failed to load WebRTC protection from module: {e}")
                print("⚠️ Falling back to inline protection...")
                # Fallback to simple protection if module fails
                proxy_ip_to_use = proxy_ip if proxy_ip else "0.0.0.0"
                webrtc_protection_script = f"""
(function() {{
    'use strict';
    const PROXY_IP = '{proxy_ip_to_use}';
    const OriginalRTCPeerConnection = window.RTCPeerConnection;
    if (!OriginalRTCPeerConnection) return;
    
    window.RTCPeerConnection = function(config, constraints) {{
        if (config && config.iceServers) {{
            config.iceServers = [];
        }}
        if (!config) config = {{}};
        config.iceTransportPolicy = 'relay';
        return new OriginalRTCPeerConnection(config, constraints);
    }};
    window.RTCPeerConnection.prototype = OriginalRTCPeerConnection.prototype;
    console.log('🔒 Basic WebRTC protection active');
}})();
"""
                scripts.append(webrtc_protection_script)
        
        # Override WebGL vendor/renderer
        if profile.webgl_vendor or profile.webgl_renderer:
            vendor = profile.webgl_vendor or ""
            renderer = profile.webgl_renderer or ""
            scripts.append(
                f"(() => {{\n"
                f" const getParameter = WebGLRenderingContext.prototype.getParameter;\n"
                f" WebGLRenderingContext.prototype.getParameter = function(param) {{\n"
                f"   if (param === 37445) return '{vendor}';\n"
                f"   if (param === 37446) return '{renderer}';\n"
                f"   return getParameter.call(this, param);\n"
                f" }};\n"
                f" }})();"
            )
        # Canvas noise injection
        if profile.canvas_noise:
            scripts.append(fingerprint.generate_canvas_noise_script())
        # Disable WebRTC (in addition to Chrome flag)
        if profile.disable_webrtc:
            scripts.append(fingerprint.generate_webrtc_disable_script())
        # Audio fingerprint
        if profile.audio_fingerprint:
            scripts.append(fingerprint.generate_audio_fingerprint_script())
        # Hardware concurrency override
        if profile.hardware_concurrency:
            hc = profile.hardware_concurrency
            scripts.append(
                f"(() => {{\n"
                f" Object.defineProperty(navigator, 'hardwareConcurrency', {{\n"
                f"   get: () => {hc}\n"
                f" }});\n"
                f" }})();"
            )
        # Fonts override: we can't truly change installed fonts but we can
        # override the availableFontList property used by some libraries.
        if profile.fonts:
            # fonts stored as comma separated list
            font_list = [f.strip() for f in profile.fonts.split(',') if f.strip()]
            if font_list:
                fonts_json = str(font_list)
                scripts.append(
                    f"(() => {{\n"
                    f" const fonts = {fonts_json};\n"
                    f" const originalAvailableFonts = () => fonts;\n"
                    f" Object.defineProperty(document, 'fonts', {{\n"
                    f"   get: () => {{\n"
                    f"     return {{\n"
                    f"       forEach: (cb) => fonts.forEach(cb),\n"
                    f"       size: fonts.length\n"
                    f"     }};\n"
                    f"   }}\n"
                    f" }});\n"
                    f" }})();"
                )
        # Register each script using Page.addScriptToEvaluateOnNewDocument
        for script in scripts:
            try:
                driver.execute_cdp_cmd(  # type: ignore
                    "Page.addScriptToEvaluateOnNewDocument",
                    {"source": script},
                )
            except Exception:
                # fall back to executing once if CDP call fails
                try:
                    driver.execute_script(script)  # type: ignore
                except Exception:
                    pass
    
    def cleanup(self) -> None:
        """Clean up temporary resources (e.g., proxy auth extension, SOCKS tunnel)."""
        if self._proxy_auth_extension_dir:
            try:
                from utils.proxy_auth_extension import cleanup_proxy_auth_extension
                cleanup_proxy_auth_extension(self._proxy_auth_extension_dir)
                self._proxy_auth_extension_dir = None
                print("🧹 Cleaned up proxy auth extension")
            except Exception as e:
                print(f"Warning: Failed to cleanup proxy auth extension: {e}")
        
        if self._socks_tunnel:
            try:
                self._socks_tunnel.stop()  # type: ignore
                self._socks_tunnel = None
                print("🧹 Cleaned up SOCKS5 tunnel")
            except Exception as e:
                print(f"Warning: Failed to cleanup SOCKS5 tunnel: {e}")
    
    def __del__(self) -> None:
        """Destructor to ensure cleanup."""
        self.cleanup()