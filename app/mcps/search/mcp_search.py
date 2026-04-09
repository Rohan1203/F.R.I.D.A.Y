import webbrowser

from mcps.base import BaseMCP
from mcps.browser.utils import build_google_search_url


class SearchMCP(BaseMCP):
    name = "search"
    description = "Handles explicit search requests"

    def can_handle(self, query: str) -> bool:
        keywords = ["search for", "find", "look up"]
        can_handle_query = any(k in query.lower() for k in keywords)
        self.logger.debug("SearchMCP can_handle=%s", can_handle_query)
        return can_handle_query

    def handle(self, query: str) -> str:
        self.logger.info("SearchMCP handling query")

        normalized_query = query.strip()
        for prefix in ("search for", "find", "look up"):
            if normalized_query.lower().startswith(prefix):
                normalized_query = normalized_query[len(prefix):].strip()
                break

        if not normalized_query:
            self.logger.warning("SearchMCP received empty normalized query")
            return "Please tell me what you'd like me to search for."

        url = build_google_search_url(normalized_query)

        try:
            webbrowser.open(url)
        except Exception:
            self.logger.error("SearchMCP failed to open browser", exc_info=True)
            return "I couldn't open the browser right now."

        self.logger.info("SearchMCP opened browser search")
        return f"Searching for {normalized_query}"