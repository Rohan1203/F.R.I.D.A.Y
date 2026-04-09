import platform

from mcps.base import BaseMCP


class SystemMCP(BaseMCP):
    name = "system"
    description = "Handles basic system information requests"

    def can_handle(self, query: str) -> bool:
        keywords = ["system info", "system status", "machine info", "device info"]
        can_handle_query = any(k in query.lower() for k in keywords)
        self.logger.debug("SystemMCP can_handle=%s", can_handle_query)
        return can_handle_query

    def handle(self, query: str) -> str:
        self.logger.info("SystemMCP handling query")

        try:
            system_summary = (
                f"{platform.system()} {platform.release()} ({platform.machine()})"
            )
        except Exception:
            self.logger.error("SystemMCP failed to gather system metadata", exc_info=True)
            return "I couldn't retrieve system information right now."

        self.logger.debug("SystemMCP summary=%s", system_summary)
        return f"System info: {system_summary}"