from services.logger import get_logger

logger = get_logger(__name__)


def detect_wake_word(transcript: str, wake_word: str = "friday") -> bool:
    if not transcript:
        logger.warning("Wake-word detection received empty transcript")
        return False

    matched = wake_word.lower() in transcript.lower()

    if matched:
        logger.info("Wake word detected")
    else:
        logger.debug("Wake word not detected")

    return matched