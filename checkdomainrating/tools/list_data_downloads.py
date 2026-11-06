from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import CheckDomainRatingError, downloads


class ListDataDownloadsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            result = downloads(self.runtime.credentials["api_key"])
        except CheckDomainRatingError as error:
            yield self.create_text_message(f"CheckDomainRating.com error: {error}")
            return

        lines = [
            f"{item.get('month')}: {item.get('filename')} ({item.get('domain_count')} domains)"
            for item in result.get("downloads", [])
        ]
        yield self.create_text_message("\n".join(lines) or "No files for this key.")
        yield self.create_json_message(result)
