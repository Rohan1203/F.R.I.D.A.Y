# mcps/browser/mcp_browser.py

import webbrowser
from mcps.base import BaseMCP
from mcps.browser.utils import build_google_search_url

class BrowserMCP(BaseMCP):
    name = "browser"
    description = "Searches internet and opens browser"

    def can_handle(self, query: str) -> bool:
        keywords = ["search", "google", "open website", "look up"]
        can_handle_query = any(k in query.lower() for k in keywords)
        self.logger.debug("BrowserMCP can_handle=%s", can_handle_query)
        return can_handle_query

    def handle(self, query: str) -> str:
        search_query = query.replace("search", "").strip()

        if not search_query:
            self.logger.warning("BrowserMCP received empty search query")
            return "Please tell me what you'd like me to search for."
        url = build_google_search_url(search_query)

        self.logger.info("BrowserMCP opening browser search")
        self.logger.debug("BrowserMCP URL: %s", url)

        try:
            webbrowser.open(url)
        except Exception:
            self.logger.error("Failed to open browser search URL", exc_info=True)
            return "I couldn't open the browser right now."
        return f"Searching for {search_query}"