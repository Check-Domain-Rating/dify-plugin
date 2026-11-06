from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from client import CheckDomainRatingError, key_is_valid


class CheckDomainRatingProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("api_key") or "").strip()
        if not api_key:
            raise ToolProviderCredentialValidationError("Enter your CheckDomainRating.com API key.")
        try:
            valid = key_is_valid(api_key)
        except CheckDomainRatingError as error:
            raise ToolProviderCredentialValidationError(str(error)) from None
        if not valid:
            raise ToolProviderCredentialValidationError("That API key was not accepted.")
