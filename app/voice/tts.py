# voice/tts.py

import os
from services.logger import get_logger

logger = get_logger(__name__)

def speak(text: str):
    if not text:
        logger.warning("Skipped TTS because text was empty")
        return

    logger.debug("Sending response to system TTS")
    safe_text = text.replace("\"", "\\\"")
    exit_code = os.system(f'say "{safe_text}"')

    if exit_code != 0:
        logger.error("System TTS command failed with exit code %s", exit_code)
        return

    logger.info("TTS output completed")
