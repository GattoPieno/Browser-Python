import asyncio
from playwright.async_api import async_playwright

class BrowserCtx:
    def __init__(self):
        self.pw = None
        self.ctx = None
        self.page = None

    async def start(self):
        self.pw = await async_playwright().start()
        self.ctx = await self.pw.chromium.launch_persistent_context(
            "profiles/recorder",
            headless=False,
            args=[
                "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
                "--webrtc-ip-handling-policy=disable_non_proxied_udp",
            ]
        )
        self.page = await self.ctx.new_page()

    async def goto(self, url: str):
        await self.page.goto(url)

    async def current_url(self):
        return self.page.url if self.page else None

    async def element_info_from_point(self, client_x: int, client_y: int):
        js = """
        (x, y) => {
          const el = document.elementFromPoint(x, y);
          function xpathFor(el){
            if (!el) return null;
            if (el.id) return '//*[@id="'+el.id+'"]';
            const parts=[];
            while (el && el.nodeType===Node.ELEMENT_NODE){
              let ix=0, sib=el.previousElementSibling;
              while(sib){ if (sib.nodeName===el.nodeName) ix++; sib=sib.previousElementSibling; }
              parts.unshift(el.nodeName.toLowerCase() + (ix ? `[${ix+1}]`: ''));
              el = el.parentElement;
            }
            return '//' + parts.join('/');
          }
          return { xpath: xpathFor(el), css: el ? el.tagName.toLowerCase() : null };
        }
        """
        return await self.page.evaluate(js, (client_x, client_y))

# Helper to run async from sync code
_browser_ctx = None
def get_browser_ctx():
    global _browser_ctx
    if _browser_ctx is None:
        _browser_ctx = BrowserCtx()
        asyncio.get_event_loop().run_until_complete(_browser_ctx.start())
    return _browser_ctx
