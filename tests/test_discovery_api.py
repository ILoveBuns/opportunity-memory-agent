from fastapi.testclient import TestClient

from app.main import app, get_serpapi_client
from app.models import DiscoveryResponse, SearchEvidence


class FakeSerpApiClient:
    def discover(self, query, engine, limit):
        return DiscoveryResponse(
            query=query,
            engine=engine,
            candidates=[
                SearchEvidence(
                    title="Live grant listing",
                    url="https://example.test/grant",
                    snippet="Applications close Friday",
                    position=1,
                    query=query,
                    engine=engine,
                    retrieved_at="2026-08-28T00:00:00Z",
                )
            ][:limit],
        )


def test_discover_endpoint_returns_source_evidence():
    app.dependency_overrides[get_serpapi_client] = lambda: FakeSerpApiClient()
    try:
        response = TestClient(app).post(
            "/discover",
            json={"query": "open source AI grants", "engine": "google", "limit": 3},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "serpapi"
    assert payload["candidates"][0]["url"] == "https://example.test/grant"
    assert payload["candidates"][0]["query"] == "open source AI grants"


def test_discover_endpoint_fails_closed_without_api_key(monkeypatch):
    monkeypatch.delenv("SERPAPI_API_KEY", raising=False)
    response = TestClient(app).post(
        "/discover", json={"query": "cash hackathons", "engine": "google"}
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "SerpApi integration is not configured"}
