"""Calls the CheckDomainRating.com API. Shared by the provider and the tools."""

from __future__ import annotations

from typing import Any

import requests

API_BASE = "https://checkdomainrating.com/api/v1"
MAX_DOMAINS = 100
TIMEOUT = (10, 60)
USER_AGENT = "dify-plugin-checkdomainrating/0.0.1"


class CheckDomainRatingError(Exception):
    def __init__(self, message: str, status: int | None = None, code: str | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.code = code


def split_domains(value: Any) -> list[str]:
    """Accept a list, or one string with domains split by commas, spaces or new lines."""
    if isinstance(value, list):
        items = [str(item) for item in value]
    else:
        items = str(value or "").replace(",", " ").split()
    return [item.strip() for item in items if item.strip()]


def _headers(api_key: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }


def _parse(response: requests.Response) -> dict[str, Any]:
    try:
        payload = response.json()
    except ValueError:
        payload = {}
    if response.status_code >= 400:
        message = payload.get("message") or f"The API sent back HTTP {response.status_code}."
        raise CheckDomainRatingError(message, response.status_code, payload.get("error"))
    return payload


def ratings(api_key: str, domains: list[str]) -> dict[str, Any]:
    if not domains:
        raise CheckDomainRatingError("Give at least one domain.")
    if len(domains) > MAX_DOMAINS:
        raise CheckDomainRatingError(
            f"{len(domains)} domains were given. One call takes at most {MAX_DOMAINS}."
        )
    try:
        response = requests.post(
            f"{API_BASE}/ratings",
            json={"domains": domains},
            headers=_headers(api_key),
            timeout=TIMEOUT,
        )
    except requests.RequestException as error:
        raise CheckDomainRatingError(f"Could not reach the API: {error.__class__.__name__}") from None
    return _parse(response)


def downloads(api_key: str) -> dict[str, Any]:
    try:
        response = requests.get(f"{API_BASE}/downloads", headers=_headers(api_key), timeout=TIMEOUT)
    except requests.RequestException as error:
        raise CheckDomainRatingError(f"Could not reach the API: {error.__class__.__name__}") from None
    return _parse(response)


def key_is_valid(api_key: str) -> bool:
    """Check a key without using up any of its daily calls.

    An empty list is turned away with 400 after the key is checked and before
    any allowance is counted. A bad key gets 401 instead.
    """
    try:
        response = requests.post(
            f"{API_BASE}/ratings",
            json={"domains": []},
            headers=_headers(api_key),
            timeout=TIMEOUT,
        )
    except requests.RequestException as error:
        raise CheckDomainRatingError(f"Could not reach the API: {error.__class__.__name__}") from None
    if response.status_code in (401, 403):
        return False
    if response.status_code in (200, 400, 422, 429):
        return True
    raise CheckDomainRatingError(f"The API sent back HTTP {response.status_code}.", response.status_code)
