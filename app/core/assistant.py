# core/assistant.py

from core.router import Router
from voice.tts import speak
from services.logger import get_logger

logger = get_logger(__name__)

class Assistant:
    def __init__(self):
        self.router = Router()
        logger.info("Assistant initialized")

    def handle_query(self, query: str):
        logger.debug("Assistant handling query")

        try:
            response = self.router.route(query)
            logger.info("Assistant generated response")
            speak(response)
            logger.debug("Assistant passed response to TTS")
            return response
        except Exception:
            logger.error("Assistant failed to handle query", exc_info=True)
            raise
