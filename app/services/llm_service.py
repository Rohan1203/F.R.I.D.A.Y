from openai import OpenAI
import os
from services.logger import get_logger

logger = get_logger(__name__)
client = None


def _get_client() -> OpenAI:
    global client

    if client is not None:
        return client

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        logger.fatal("OPENAI_API_KEY is not configured")
        raise RuntimeError("Missing OPENAI_API_KEY environment variable")

    client = OpenAI(api_key=api_key)
    logger.info("OpenAI client initialized")
    return client

def ask_llm(prompt: str) -> str:
    logger.debug("Sending prompt to LLM (length=%d)", len(prompt))

    try:
        response = _get_client().responses.create(
            model="gpt-5-nano",
            input=[
                {
                    "role": "system",
                    "content": "You are FRIDAY, Tony Stark's AI assistant. You are concise, intelligent, slightly witty, and proactive."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
    except Exception:
        logger.error("LLM request failed", exc_info=True)
        raise

    logger.info("LLM response received successfully")
    return response.output_text
