import logging
import sys
from typing import Dict

from services.config import LOG_LEVEL

LOGGER_INITIALIZED = False

LEVEL_MAP: Dict[str, int] = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warn": logging.WARNING,
    "warning": logging.WARNING,
    "error": logging.ERROR,
    "fatal": logging.FATAL,
    "critical": logging.CRITICAL,
}


def _resolve_level(level_name: str) -> int:
    return LEVEL_MAP.get(level_name.strip().lower(), logging.INFO)


def configure_logging() -> None:
    global LOGGER_INITIALIZED

    if LOGGER_INITIALIZED:
        return

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(_resolve_level(LOG_LEVEL))
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    LOGGER_INITIALIZED = True


def get_logger(name: str) -> logging.Logger:
    configure_logging()
    return logging.getLogger(name)
