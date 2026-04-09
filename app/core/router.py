# core/router.py

from mcps.browser.mcp_browser import BrowserMCP
from mcps.chat.mcp_chat import ChatMCP
from services.logger import get_logger

logger = get_logger(__name__)

class Router:
    def __init__(self):
        self.modules = [
            BrowserMCP(),
            ChatMCP(),
        ]
        logger.info("Router initialized with %d modules", len(self.modules))

    def route(self, query: str):
        logger.debug("Router evaluating query across modules")
        for module in self.modules:
            logger.debug("Checking module '%s'", module.name)

            try:
                if module.can_handle(query):
                    logger.info("Routing query to module '%s'", module.name)
                    return module.handle(query)
            except Exception:
                logger.error(
                    "Module '%s' failed while routing",
                    module.name,
                    exc_info=True,
                )

        logger.warning("No module matched query. Falling back to default response.")
        return "Sorry boss, I don't understand that yet."