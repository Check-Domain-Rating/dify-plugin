from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from client import CheckDomainRatingError, ratings, split_domains


class CheckDomainRatingsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        domains = split_domains(tool_parameters.get("domains"))
        try:
            result = ratings(self.runtime.credentials["api_key"], domains)
        except CheckDomainRatingError as error:
            yield self.create_text_message(f"CheckDomainRating.com error: {error}")
            return

        lines = []
        for row in result.get("ratings", []):
            rating = row.get("rating")
            shown = "no rating" if rating is None else f"rating: {rating}"
            lines.append(f"{row.get('domain') or row.get('input')}: {shown}")
        yield self.create_text_message("\n".join(lines) or "No ratings.")
        yield self.create_json_message(result)
