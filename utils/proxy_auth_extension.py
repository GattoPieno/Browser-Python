"""
Helper to create Chrome extension for proxy authentication.
This module generates a temporary Chrome extension that handles
SOCKS5 and HTTP proxy authentication automatically.
"""
import os
import json
import shutil
import tempfile
from typing import Optional


def create_proxy_auth_extension(
    username: str,
    password: str,
    output_dir: Optional[str] = None
) -> str:
    """
    Create a Chrome extension that handles proxy authentication.
    
    Args:
        username: Proxy username
        password: Proxy password
        output_dir: Directory to create extension (default: temp directory)
    
    Returns:
        Path to the extension directory
    """
    # Create output directory
    if output_dir is None:
        output_dir = tempfile.mkdtemp(prefix="proxy_auth_")
    else:
        os.makedirs(output_dir, exist_ok=True)
    
    # Create manifest.json
    manifest = {
        "manifest_version": 3,
        "name": "Proxy Authentication",
        "version": "1.0.0",
        "description": "Handles proxy authentication",
        "permissions": [
            "webRequest",
            "webRequestAuthProvider"
        ],
        "host_permissions": [
            "<all_urls>"
        ],
        "background": {
            "service_worker": "background.js"
        }
    }
    
    manifest_path = os.path.join(output_dir, "manifest.json")
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)
    
    # Create background.js with embedded credentials
    background_js = f"""
// Proxy Authentication Handler for SOCKS5 and HTTP proxies
const proxyCredentials = {{
  username: '{username}',
  password: '{password}'
}};

console.log('🔐 Proxy Auth Extension initialized');
console.log('👤 Username:', proxyCredentials.username);

// Handle authentication requests
chrome.webRequest.onAuthRequired.addListener(
  function(details) {{
    console.log('🔑 Auth required for:', details.url);
    console.log('📋 Details:', JSON.stringify(details));
    
    if (proxyCredentials.username && proxyCredentials.password) {{
      console.log('✅ Providing credentials for:', proxyCredentials.username);
      return {{
        authCredentials: {{
          username: proxyCredentials.username,
          password: proxyCredentials.password
        }}
      }};
    }} else {{
      console.error('❌ No credentials available!');
      return {{cancel: false}};
    }}
  }},
  {{urls: ["<all_urls>"]}},
  ['asyncBlocking']
);

console.log('✅ Proxy Auth Extension ready');
"""
    
    background_path = os.path.join(output_dir, "background.js")
    with open(background_path, "w") as f:
        f.write(background_js)
    
    return output_dir


def cleanup_proxy_auth_extension(extension_dir: str) -> None:
    """Remove temporary proxy auth extension directory."""
    if extension_dir and os.path.exists(extension_dir):
        try:
            shutil.rmtree(extension_dir)
        except Exception as e:
            print(f"Warning: Could not remove temp extension dir: {e}")
