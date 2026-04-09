# mcps/base.py

from abc import ABC, abstractmethod
from services.logger import get_logger

class BaseMCP(ABC):
    name: str
    description: str

    def __init__(self):
        self.logger = get_logger(f"mcp.{self.__class__.__name__}")
        self.logger.debug("MCP initialized")

    @abstractmethod
    def can_handle(self, query: str) -> bool:
        pass

    @abstractmethod
    def handle(self, query: str) -> str:
        pass