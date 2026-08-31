from datetime import timezone

import httpx
import pytest

from app.serpapi import SerpApiClient, SerpApiError, canonicalize_url


def client_for(payload: dict, status_code: int = 200) -> SerpApiClient:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(status_code, json=payload, request=request)
    )
    return SerpApiClient("test-key", client=httpx.Client(transport=transport))


def test_canonicalize_url_removes_tracking_and_fragment():
    assert canonicalize_url(
        "HTTPS://Example.com/path/?utm_source=newsletter&keep=yes#details"
    ) == "https://example.com/path?keep=yes"


@pytest.mark.parametrize("url", ["javascript:alert(1)", "data:text/plain,bad", "/relative"])
def test_canonicalize_url_rejects_non_web_protocols(url):
    with pytest.raises(ValueError, match="HTTP or HTTPS"):
        canonicalize_url(url)


def test_discover_normalizes_and_deduplicates_live_evidence_shape():
    client = client_for(
        {
            "organic_results": [
                {
                    "position": 1,
                    "title": "Open source bounty",
                    "link": "https://example.com/bounty?utm_source=search",
                    "snippet": "$500 bounty closes Friday",
                },
                {
                    "position": 2,
                    "title": "Duplicate listing",
                    "link": "https://example.com/bounty#apply",
                    "snippet": "same source",
                },
            ],
            "news_results": [
                {
                    "position": 3,
                    "title": "New AI grant",
                    "link": "https://news.example/grant",
                    "snippet": "Applications opened today",
                }
            ],
        }
    )

    result = client.discover("AI grants and bounties", limit=10)

    assert result.provider == "serpapi"
    assert [item.title for item in result.candidates] == [
        "Open source bounty",
        "New AI grant",
    ]
    assert result.candidates[0].url == "https://example.com/bounty"
    assert result.candidates[0].retrieved_at.tzinfo == timezone.utc


def test_discover_honors_limit():
    client = client_for(
        {
            "organic_results": [
                {"title": f"Result {index}", "link": f"https://e.test/{index}"}
                for index in range(4)
            ]
        }
    )

    assert len(client.discover("cash hackathons", limit=2).candidates) == 2


def test_discover_skips_non_web_result_urls():
    client = client_for(
        {
            "organic_results": [
                {"title": "Unsafe", "link": "javascript:alert(1)"},
                {"title": "Official", "link": "https://example.test/official"},
            ]
        }
    )

    assert [item.title for item in client.discover("cash hackathons").candidates] == [
        "Official"
    ]


def test_serpapi_error_payload_fails_closed():
    with pytest.raises(SerpApiError, match="Invalid API key"):
        client_for({"error": "Invalid API key"}).discover("open source grants")


def test_serpapi_http_error_fails_closed():
    with pytest.raises(SerpApiError, match="request failed"):
        client_for({"message": "down"}, status_code=503).discover(
            "open source grants"
        )
