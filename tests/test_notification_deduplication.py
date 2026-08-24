from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.demo_repository import DemoRepository
from app.init_db import SCHEMA
from app.main import app, get_repository
from app.models import OpportunityCreate


def make_opportunity(repository: DemoRepository):
    return repository.create(
        OpportunityCreate(
            name="Semifinal result follow-up",
            reward_usd=500,
            deadline=datetime.now(timezone.utc) + timedelta(days=1),
            confidence=0.8,
            next_action="Notify once when the official result changes",
        )
    )


def test_notification_intent_is_deduplicated_without_storing_content() -> None:
    repository = DemoRepository()
    opportunity = make_opportunity(repository)
    payload = {
        "channel": "email",
        "deduplication_key": "goai-top30-result-v1",
        "content": "A verified GOAI result requires human review",
    }
    app.dependency_overrides[get_repository] = lambda: repository
    try:
        client = TestClient(app)
        first = client.post(
            f"/opportunities/{opportunity.id}/notification-intents", json=payload
        )
        retry = client.post(
            f"/opportunities/{opportunity.id}/notification-intents", json=payload
        )
        memory = client.get(f"/opportunities/{opportunity.id}/memory").json()
    finally:
        app.dependency_overrides.clear()

    assert first.status_code == retry.status_code == 201
    assert first.json() == retry.json()
    assert payload["content"] not in first.text
    assert first.json()["content_bytes"] == len(payload["content"].encode())
    assert sum("notification intent" in event["detail"] for event in memory) == 1


def test_notification_key_reuse_with_changed_content_fails_closed() -> None:
    repository = DemoRepository()
    opportunity = make_opportunity(repository)
    url = f"/opportunities/{opportunity.id}/notification-intents"
    base = {
        "channel": "in_app",
        "deduplication_key": "deadline-reminder-v1",
        "content": "Deadline is tomorrow",
    }
    app.dependency_overrides[get_repository] = lambda: repository
    try:
        client = TestClient(app)
        first = client.post(url, json=base)
        conflict = client.post(url, json={**base, "content": "Deadline changed"})
    finally:
        app.dependency_overrides.clear()

    assert first.status_code == 201
    assert conflict.status_code == 409
    assert conflict.json()["detail"] == (
        "notification key already binds different content"
    )


def test_notification_intent_requires_existing_opportunity() -> None:
    app.dependency_overrides[get_repository] = DemoRepository
    try:
        response = TestClient(app).post(
            "/opportunities/00000000-0000-0000-0000-000000000099/notification-intents",
            json={
                "channel": "webhook",
                "deduplication_key": "missing-opportunity-v1",
                "content": "This must not be recorded",
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 404


def test_persistent_schema_enforces_deduplication_without_raw_content() -> None:
    notification_schema = SCHEMA.split(
        "CREATE TABLE IF NOT EXISTS notification_intents", 1
    )[1]
    assert "UNIQUE (opportunity_id, channel, deduplication_key)" in notification_schema
    assert "content_digest STRING NOT NULL" in notification_schema
    assert "content_bytes INT8 NOT NULL" in notification_schema
    assert "content STRING" not in notification_schema
