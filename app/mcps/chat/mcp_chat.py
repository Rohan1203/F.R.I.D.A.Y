# mcps/chat/mcp_chat.py

from mcps.base import BaseMCP
from services.llm_service import ask_llm

class ChatMCP(BaseMCP):
    name = "chat"
    description = "Handles general AI conversation"

    def can_handle(self, query: str) -> bool:
        self.logger.debug("ChatMCP selected as fallback handler")
        return True  # fallback module

    def handle(self, query: str) -> str:
        self.logger.info("ChatMCP handling query")

        try:
            response = ask_llm(query)
            self.logger.debug("ChatMCP generated response")
            return response
        except Exception:
            self.logger.error("ChatMCP failed to generate response", exc_info=True)
            return "I hit an issue while reaching the language model."
