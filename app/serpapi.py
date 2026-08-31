from datetime import datetime, timezone
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

from .models import DiscoveryResponse, SearchEngine, SearchEvidence


class SerpApiError(RuntimeError):
    """Raised when SerpApi cannot produce a trustworthy search response."""


def canonicalize_url(value: str) -> str:
    """Remove fragments and common tracking parameters for stable deduplication."""
    parts = urlsplit(value.strip())
    if parts.scheme.lower() not in {"http", "https"} or not parts.hostname:
        raise ValueError("Search result URL must use HTTP or HTTPS")
    retained_query = [
        (key, item)
        for key, item in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        and key.lower() not in {"gclid", "fbclid"}
    ]
    return urlunsplit(
        (
            parts.scheme.lower(),
            parts.netloc.lower(),
            parts.path.rstrip("/") or "/",
            urlencode(retained_query),
            "",
        )
    )


class SerpApiClient:
    """Fetch structured live search evidence from SerpApi."""

    def __init__(
        self,
        api_key: str,
        client: httpx.Client | None = None,
        base_url: str = "https://serpapi.com/search.json",
    ):
        if not api_key.strip():
            raise ValueError("SERPAPI_API_KEY is required")
        self.api_key = api_key
        self.client = client or httpx.Client(timeout=20.0)
        self.base_url = base_url

    def discover(
        self, query: str, engine: SearchEngine = "google", limit: int = 10
    ) -> DiscoveryResponse:
        response = self.client.get(
            self.base_url,
            params={"api_key": self.api_key, "engine": engine, "q": query},
        )
        try:
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as error:
            raise SerpApiError("SerpApi request failed") from error

        if payload.get("error"):
            raise SerpApiError(str(payload["error"]))

        retrieved_at = datetime.now(timezone.utc)
        candidates = self._extract(payload, query, engine, limit, retrieved_at)
        return DiscoveryResponse(
            query=query,
            engine=engine,
            candidates=candidates,
        )

    @staticmethod
    def _extract(
        payload: dict[str, Any],
        query: str,
        engine: SearchEngine,
        limit: int,
        retrieved_at: datetime,
    ) -> list[SearchEvidence]:
        sections = ("organic_results", "news_results", "jobs_results")
        seen: set[str] = set()
        results: list[SearchEvidence] = []
        fallback_position = 0

        for section in sections:
            for item in payload.get(section, []):
                fallback_position += 1
                raw_url = item.get("link") or item.get("share_link")
                title = str(item.get("title") or "").strip()
                if not raw_url or not title:
                    continue
                try:
                    url = canonicalize_url(str(raw_url))
                except ValueError:
                    continue
                if url in seen:
                    continue
                seen.add(url)
                results.append(
                    SearchEvidence(
                        title=title,
                        url=url,
                        snippet=str(
                            item.get("snippet")
                            or item.get("description")
                            or item.get("company_name")
                            or ""
                        ).strip(),
                        position=int(item.get("position") or fallback_position),
                        query=query,
                        engine=engine,
                        retrieved_at=retrieved_at,
                    )
                )
                if len(results) >= limit:
                    return results
        return results
