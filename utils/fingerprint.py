"""
Fingerprint utilities for the Antidetect Browser.

This module provides helper functions and constants used to spoof
browser fingerprinting techniques. These functions can be used to
randomly generate plausible User-Agent strings, WebGL vendor/renderer
pairs, canvas noise injection scripts, and other attributes that
contribute to a unique browser fingerprint.
"""

from __future__ import annotations

import random
import json
from typing import Dict, Tuple, Optional


# A small sample of popular desktop user agent strings. In a real-world
# application this list should be expanded and updated regularly.
USER_AGENTS = [
    # Chrome on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36",
    # Firefox on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:116.0) Gecko/20100101 Firefox/116.0",
    # Edge on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36 Edg/116.0.1938.62",
    # Chrome on macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_2) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/116.0.5845.187 Safari/537.36",
    # Firefox on macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13.5; rv:116.0) Gecko/20100101 Firefox/116.0",
]


def get_random_user_agent() -> str:
    """Return a random user agent string from the predefined list."""
    return random.choice(USER_AGENTS)


# Predefined WebGL vendor and renderer pairs. These values are commonly
# observed on different operating systems and GPU drivers. The selection
# should be expanded for increased variety.
WEBGL_OPTIONS: Tuple[Tuple[str, str], ...] = (
    ("Intel Inc.", "Intel Iris OpenGL Engine"),
    ("NVIDIA Corporation", "NVIDIA GeForce GTX 1050/PCIe/SSE2"),
    ("AMD", "AMD Radeon RX 580 Series"),
)


def get_random_webgl() -> Tuple[str, str]:
    """Return a random WebGL vendor and renderer pair."""
    return random.choice(WEBGL_OPTIONS)


def generate_canvas_noise_script() -> str:
    """
    Return a JavaScript snippet that adds subtle random noise to Canvas
    rendering operations. This technique mitigates canvas
    fingerprinting by altering the pixel values produced by calls to
    ``toDataURL()`` or ``getImageData()``.

    The script overrides the ``getContext`` function on HTMLCanvasElement
    to wrap certain drawing operations, injecting random values into
    pixel data. It is designed to run in the context of the page via
    Selenium's ``execute_cdp_cmd"" or ``execute_script`` methods.
    """
    return (
        "(() => {"
        " const toDataURL = HTMLCanvasElement.prototype.toDataURL;"
        " HTMLCanvasElement.prototype.toDataURL = function() {"
        "   const context = this.getContext('2d');"
        "   const imageData = context.getImageData(0, 0, this.width, this.height);"
        "   for (let i = 0; i < imageData.data.length; i += 4) {"
        "     imageData.data[i] += Math.floor(Math.random() * 10) - 5;"
        "     imageData.data[i+1] += Math.floor(Math.random() * 10) - 5;"
        "     imageData.data[i+2] += Math.floor(Math.random() * 10) - 5;"
        "   }"
        "   context.putImageData(imageData, 0, 0);"
        "   return toDataURL.apply(this, arguments);"
        " };"
        "})();"
    )


def generate_webrtc_disable_script() -> str:
    """
    Return a JavaScript snippet that disables WebRTC peer connections.
    By deleting the ``RTCPeerConnection`` and ``webkitRTCPeerConnection``
    constructors, the browser is prevented from establishing WebRTC
    connections which can leak the user's real IP address.
    """
    return (
        "(() => {"
        " delete window.RTCPeerConnection;"
        " delete window.webkitRTCPeerConnection;"
        "})();"
    )


def generate_audio_fingerprint_script() -> str:
    """
    Return a JavaScript snippet that alters audio fingerprinting.
    The script wraps the creation of AudioContext and manipulates
    properties such as channel count and sample rate to slightly
    randomize the resulting fingerprint.
    """
    return (
        "(() => {"
        " const originalGetChannelData = AudioBuffer.prototype.getChannelData;"
        " AudioBuffer.prototype.getChannelData = function() {"
        "   const data = originalGetChannelData.apply(this, arguments);"
        "   for (let i = 0; i < data.length; i += 100) {"
        "     data[i] += Math.random() * 0.0001;"
        "   }"
        "   return data;"
        " };"
        "})();"
    )


def default_timezone() -> str:
    """Return the system's default timezone name if available."""
    try:
        import time
        return time.tzname[0]
    except Exception:
        return "UTC"


def get_default_lat_lon() -> Tuple[float, float]:
    """Return default latitude and longitude values.

    These values can be overridden when creating a profile. Providing
    realistic coordinates that roughly match the proxy location helps
    maintain plausible consistency.
    """
    # Default to New York City coordinates as a placeholder
    return 40.7128, -74.0060


def hardware_concurrency_options() -> Tuple[int, ...]:
    """Provide a set of plausible CPU core counts."""
    return (2, 4, 8, 16)