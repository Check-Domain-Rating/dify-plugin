"""Tests for the Dify plugin.

Unit tests mock the HTTP calls. The live tests run only when
CHECKDOMAINRATING_API_KEY is set, against CHECKDOMAINRATING_BASE_URL
(for example http://localhost:3007).
"""

import os
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checkdomainrating"))

import client  # noqa: E402
from provider.checkdomainrating import CheckDomainRatingProvider  # noqa: E402
from tools.check_domain_ratings import CheckDomainRatingsTool  # noqa: E402
from tools.list_data_downloads import ListDataDownloadsTool  # noqa: E402
from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402

RATINGS = {
    "month": "2025-12",
    "count": 2,
    "ratings": [
        {"input": "example.com", "domain": "example.com", "rating": 38},
        {"input": "nope", "domain": None, "rating": None},
    ],
}


def response(status: int, payload: dict) -> mock.Mock:
    return mock.Mock(status_code=status, json=mock.Mock(return_value=payload))


def run(tool_class, params, key="cdr_test"):
    tool = tool_class.from_credentials({"api_key": key})
    return list(tool.invoke(params))


def test_split_domains() -> None:
    assert client.split_domains("a.com, b.com\nc.com  d.com") == ["a.com", "b.com", "c.com", "d.com"]
    assert client.split_domains(["a.com", " "]) == ["a.com"]
    assert client.split_domains(None) == []


def test_ratings_tool_text_and_json() -> None:
    with mock.patch("client.requests.post", return_value=response(200, RATINGS)) as post:
        messages = run(CheckDomainRatingsTool, {"domains": "example.com, nope"})
    assert post.call_args.kwargs["json"] == {"domains": ["example.com", "nope"]}
    assert post.call_args.kwargs["headers"]["Authorization"] == "Bearer cdr_test"
    assert post.call_args.args[0] == "https://checkdomainrating.com/api/v1/ratings"
    assert messages[0].message.text == "example.com: rating: 38\nnope: no rating"
    assert messages[1].message.json_object == RATINGS


def test_ratings_tool_limits_and_errors() -> None:
    too_many = ", ".join(f"d{i}.com" for i in range(101))
    assert "at most 100" in run(CheckDomainRatingsTool, {"domains": too_many})[0].message.text
    limited = response(429, {"error": "daily_limit_reached", "message": "A free key answers 25 requests a day."})
    with mock.patch("client.requests.post", return_value=limited):
        text = run(CheckDomainRatingsTool, {"domains": "example.com"})[0].message.text
    assert "25 requests a day" in text


def test_downloads_tool() -> None:
    payload = {"downloads": [{"month": "2025-12", "filename": "2025-12.parquet", "domain_count": 1000}]}
    with mock.patch("client.requests.get", return_value=response(200, payload)):
        messages = run(ListDataDownloadsTool, {})
    assert messages[0].message.text == "2025-12: 2025-12.parquet (1000 domains)"


def test_provider_validation() -> None:
    provider = CheckDomainRatingProvider()
    with mock.patch("client.requests.post", return_value=response(400, {})) as post:
        provider._validate_credentials({"api_key": "cdr_good"})
    assert post.call_args.kwargs["json"] == {"domains": []}
    with mock.patch("client.requests.post", return_value=response(401, {})):
        with pytest.raises(ToolProviderCredentialValidationError):
            provider._validate_credentials({"api_key": "cdr_bad"})
    with pytest.raises(ToolProviderCredentialValidationError):
        provider._validate_credentials({"api_key": ""})


live = pytest.mark.skipif(not os.environ.get("CHECKDOMAINRATING_API_KEY"), reason="no API key set")


@pytest.fixture
def live_base(monkeypatch: pytest.MonkeyPatch) -> str:
    base = os.environ.get("CHECKDOMAINRATING_BASE_URL", "https://checkdomainrating.com")
    monkeypatch.setattr(client, "API_BASE", f"{base}/api/v1")
    return os.environ["CHECKDOMAINRATING_API_KEY"]


@live
def test_live_ratings(live_base: str) -> None:
    messages = run(CheckDomainRatingsTool, {"domains": "example.com https://www.bbc.co.uk/news"}, live_base)
    assert "bbc.co.uk: rating:" in messages[0].message.text
    assert messages[1].message.json_object["count"] == 2


@live
def test_live_key_check(live_base: str) -> None:
    assert client.key_is_valid(live_base) is True
    assert client.key_is_valid("cdr_not_a_real_key") is False
