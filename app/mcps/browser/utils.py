import urllib.parse

from services.logger import get_logger

logger = get_logger(__name__)


def build_google_search_url(query: str) -> str:
    logger.debug("Building Google search URL")

    normalized_query = query.strip()
    if not normalized_query:
        logger.warning("Empty query received while building search URL")
        return "https://www.google.com"

    url = f"https://www.google.com/search?q={urllib.parse.quote(normalized_query)}"
    logger.info("Google search URL generated")
    return url