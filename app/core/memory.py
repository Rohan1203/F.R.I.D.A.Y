from services.logger import get_logger

logger = get_logger(__name__)


class ConversationMemory:
    def __init__(self, max_items: int = 25):
        self.max_items = max_items
        self.history: list[str] = []
        logger.info("Conversation memory initialized (max_items=%d)", self.max_items)

    def add(self, message: str) -> None:
        if not message:
            logger.warning("Skipped adding empty message to memory")
            return

        self.history.append(message)
        if len(self.history) > self.max_items:
            self.history.pop(0)
            logger.debug("Conversation memory reached capacity, oldest entry removed")

        logger.debug("Conversation memory updated (total=%d)", len(self.history))

    def get_all(self) -> list[str]:
        logger.debug("Conversation memory retrieved (total=%d)", len(self.history))
        return list(self.history)

    def clear(self) -> None:
        self.history.clear()
        logger.info("Conversation memory cleared")