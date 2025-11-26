

from playwright.sync_api import sync_playwright
import time
import os
from pathlib import Path

# ------------------------------------------------------------
# Utility
# ------------------------------------------------------------
def normalize_url(url: str) -> str:
    """Chuẩn hóa URL và tự thêm https:// nếu thiếu"""
    url = (url or "").strip()
    if not url:
        return "https://example.com"
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


# ------------------------------------------------------------
# FlowRunner: kết nối với Canvas
# ------------------------------------------------------------
class FlowRunner:
    def start(self):
        """Thread-compatible entry point for running the flow."""
        self.run()
    def __init__(self, nodes=None, connections=None, logger=None, log_panel=None):
        self.nodes = {n["id"]: n for n in (nodes or [])}
        self.connections = connections or []
        self.logger = logger or print
        self.log_panel = log_panel
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.stop_requested = False
        self.keep_browser_open = True
        self.variables = {}

    # ---------- Logging ----------
    def log(self, message):
        ts = time.strftime("[%H:%M:%S]")
        msg = f"{ts} {message}"
        print(msg)
        if self.log_panel:
            try:
                self.log_panel.append_log(msg)
            except Exception:
                pass

    # ---------- Main Run ----------
    def run(self):
        self.log("🚀 Starting flow execution...")
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=False,
                args=[
                    "--ignore-certificate-errors",
                    "--disable-web-security",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                ],
            )
            self.context = self.browser.new_context(
                viewport={"width": 1366, "height": 768},
                ignore_https_errors=True,
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36",
            )
            self.page = self.context.new_page()
            self.page.set_default_timeout(30000)

            # tìm node bắt đầu (không có connection “to”)
            targets = {c["to"] for c in self.connections}
            start_nodes = [nid for nid in self.nodes if nid not in targets]
            if not start_nodes:
                self.log("❌ No start node found.")
                return

            current = start_nodes[0]
            while current and not self.stop_requested:
                node = self.nodes.get(current)
                self.execute_node(node)

                # tìm connection kế tiếp (từ node hiện tại → node tiếp)
                next_conns = [c for c in self.connections if c["from"] == current]
                if not next_conns:
                    break  # không có node sau
                current = next_conns[0]["to"]

            if not self.stop_requested:
                self.log("✅ Flow completed successfully!")
                self.log("🔒 Browser will remain open until you close it manually.")
                while self.keep_browser_open:
                    time.sleep(1)

        except Exception as e:
            self.log(f"❌ [Error] Flow execution failed: {e}")

    # ---------- Node Dispatcher ----------
    def execute_node(self, node):
        node_type = node.get("type", "").lower()
        params = node.get("params", {})
        self.log(f"[DEBUG] EXECUTING NODE: {node_type.upper()} | PARAMS: {params}")

        mapping = {
            # browser & navigation
            "open_url": self.node_open_url,
            "reload_page": self.node_reload_page,
            "go_back": self.node_go_back,
            "go_forward": self.node_go_forward,
            # interaction
            "click": self.node_click,
            "type_text": self.node_type_text,
            "press_key": self.node_press_key,
            "scroll": self.node_scroll,
            "sleep": self.node_sleep,
            # data / util
            "screenshot": self.node_screenshot,
            "javascript": self.node_javascript,
            "element_exists": self.node_element_exists,
            "get_url": self.node_get_url,
            "set_variable": self.node_set_variable,
            "get_variable": self.node_get_variable,
            # ai
            "ai": self.node_ai,
            # flow control
            "stop": self.node_stop,
        }

        func = mapping.get(node_type)
        if func:
            try:
                func(params)
            except Exception as e:
                self.log(f"❌ Node {node_type} failed: {e}")
        else:
            self.log(f"⚠️ Unknown node type: {node_type}")

    # ------------------------------------------------------------
    # 🌐 Browser / Navigation
    # ------------------------------------------------------------
    def node_open_url(self, params):
        url = normalize_url(params.get("url") or "https://example.com")
        self.log(f"🌐 Opening URL: {url}")
        try:
            self.page.goto(url, wait_until="networkidle", timeout=30000)
            self.log(f"✅ Page loaded: {url}")
        except Exception as e:
            self.log(f"❌ [Error] Open URL failed: {e}")

    def node_reload_page(self, _):
        self.log("🔄 Reloading page...")
        self.page.reload(wait_until="load")
        self.log("✅ Reload success")

    def node_go_back(self, _):
        self.log("◀️ Go Back")
        self.page.go_back()

    def node_go_forward(self, _):
        self.log("▶️ Go Forward")
        self.page.go_forward()

    # ------------------------------------------------------------
    # 🖱️ User Interaction
    # ------------------------------------------------------------
    def node_click(self, params):
        selector = params.get("selector") or params.get("target", "")
        if not selector:
            self.log("⚠️ No selector for Click node.")
            return
        if not selector.startswith(("xpath=", "css=")):
            selector = "xpath=" + selector if selector.startswith("/") else "css=" + selector
        self.log(f"👆 Clicking {selector}")
        try:
            self.page.wait_for_selector(selector, state="visible")
            self.page.click(selector)
            self.log(f"✅ Clicked element: {selector}")
        except Exception as e:
            self.log(f"❌ Click failed: {e}")

    def node_type_text(self, params):
        selector = params.get("selector", "")
        text = params.get("text", "")
        if not selector:
            self.log("⚠️ No selector for TypeText node.")
            return
        if not selector.startswith(("xpath=", "css=")):
            selector = "xpath=" + selector if selector.startswith("/") else "css=" + selector
        self.log(f"⌨️ Typing '{text}' into {selector}")
        try:
            self.page.wait_for_selector(selector, state="visible")
            locator = self.page.locator(selector)
            locator.click()
            locator.fill("")  # clear input
            for ch in text:
                locator.type(ch, delay=50)
            self.log(f"✅ Typed '{text}' into {selector}")
        except Exception as e:
            self.log(f"❌ TypeText failed: {e}")

    def node_press_key(self, params):
        key = params.get("key", "Enter")
        self.log(f"⌨️ Pressing key {key}")
        self.page.keyboard.press(key)

    def node_scroll(self, params):
        y = int(params.get("y", 500))
        self.log(f"🖱️ Scrolling {y}px down")
        self.page.mouse.wheel(0, y)

    def node_sleep(self, params):
        duration = float(params.get("duration", 1))
        self.log(f"⏱️ Sleeping {duration}s...")
        time.sleep(duration)

    # ------------------------------------------------------------
    # 📊 Data / JavaScript / Variable
    # ------------------------------------------------------------
    def node_screenshot(self, params):
        folder = params.get("folder", "screenshots")
        Path(folder).mkdir(exist_ok=True)
        filename = params.get("filename", f"screenshot_{int(time.time())}.png")
        path = os.path.join(folder, filename)
        self.page.screenshot(path=path)
        self.log(f"📸 Screenshot saved: {path}")

    def node_javascript(self, params):
        code = params.get("code", "")
        if not code:
            self.log("⚠️ No JavaScript code provided.")
            return
        self.log("📜 Executing JavaScript...")
        try:
            result = self.page.evaluate(code)
            self.log(f"✅ JS Result: {result}")
        except Exception as e:
            self.log(f"❌ JS execution failed: {e}")

    def node_element_exists(self, params):
        selector = params.get("selector", "")
        if not selector:
            self.log("⚠️ No selector for ElementExists node.")
            return
        try:
            self.page.wait_for_selector(selector, timeout=3000)
            self.log(f"✅ Element exists: {selector}")
        except:
            self.log(f"❌ Element not found: {selector}")

    def node_get_url(self, _):
        self.log(f"🔗 Current URL: {self.page.url}")

    def node_set_variable(self, params):
        name = params.get("name")
        value = params.get("value")
        self.variables[name] = value
        self.log(f"💾 Set variable {name} = {value}")

    def node_get_variable(self, params):
        name = params.get("name")
        val = self.variables.get(name)
        self.log(f"📦 Get variable {name} = {val}")
        return val

    # ------------------------------------------------------------
    # 🤖 AI Node (placeholder)
    # ------------------------------------------------------------
    def node_ai(self, params):
        prompt = params.get("prompt", "")
        self.log(f"🤖 AI Node executing: {prompt}")
        self.variables["ai_result"] = "AI response placeholder"
        self.log("🧠 AI result stored in variable 'ai_result'")

    # ------------------------------------------------------------
    # 🛑 Stop
    # ------------------------------------------------------------
    def node_stop(self, params):
        reason = params.get("reason", "Normal stop")
        keep_open = params.get("keep_browser_open", True)
        self.log(f"🛑 Stopping flow: {reason}")
        self.keep_browser_open = keep_open
        self.stop_requested = True
        if not keep_open and self.browser:
            self.browser.close()

