#!/usr/bin/env python3
"""Emit a synthetic, reproducible GOAI semifinal evidence receipt."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from app.demo_repository import DemoRepository
from app.main import app, get_repository


def run_benchmark() -> dict:
    repository = DemoRepository()
    app.dependency_overrides[get_repository] = lambda: repository
    try:
        client = TestClient(app)
        now = datetime.now(timezone.utc)
        urgent = client.post(
            "/opportunities",
            json={
                "name": "Synthetic deadline evidence",
                "reward_usd": 250,
                "deadline": (now + timedelta(hours=6)).isoformat(),
                "confidence": 0.9,
                "next_action": "Verify the evidence package",
            },
        ).json()
        client.post(
            "/opportunities",
            json={
                "name": "Synthetic distant opportunity",
                "reward_usd": 500,
                "deadline": (now + timedelta(days=20)).isoformat(),
                "confidence": 0.5,
                "next_action": "Wait for the future review window",
            },
        )
        ranked = client.get("/actions").json()

        client.post(
            f"/opportunities/{urgent['id']}/events",
            json={
                "kind": "blocker",
                "detail": "Synthetic benchmark: required receipt is missing",
                "status": "blocked",
                "next_action": "Attach the missing receipt",
            },
        )
        client.post(
            f"/opportunities/{urgent['id']}/events",
            json={
                "kind": "progress",
                "detail": "Synthetic benchmark: required receipt attached",
                "status": "active",
                "next_action": "Run deterministic verification",
            },
        )

        evidence = "synthetic reproducible artifact"
        expected_sha256 = hashlib.sha256(evidence.encode()).hexdigest()
        execution_payload = {
            "evidence": evidence,
            "expected_sha256": expected_sha256,
            "idempotency_key": "semifinal-benchmark-evidence-v1",
        }
        execution_url = f"/opportunities/{urgent['id']}/executions/evidence-check"
        first_execution = client.post(execution_url, json=execution_payload).json()
        retry_execution = client.post(execution_url, json=execution_payload).json()
        client.post(
            f"/executions/{first_execution['id']}/approve",
            json={"note": "Synthetic benchmark approval"},
        )
        completed_execution = client.post(
            f"/executions/{first_execution['id']}/run"
        ).json()

        notification_content = "Synthetic verified status changed"
        notification_payload = {
            "channel": "in_app",
            "deduplication_key": "semifinal-benchmark-notification-v1",
            "content": notification_content,
        }
        notification_url = f"/opportunities/{urgent['id']}/notification-intents"
        first_notification = client.post(
            notification_url, json=notification_payload
        ).json()
        retry_notification = client.post(
            notification_url, json=notification_payload
        ).json()
        conflict_status = client.post(
            notification_url,
            json={**notification_payload, "content": "Changed synthetic content"},
        ).status_code

        memory = client.get(f"/opportunities/{urgent['id']}/memory").json()
        final_action = next(
            item for item in client.get("/actions").json()
            if item["opportunity"]["id"] == urgent["id"]
        )
    finally:
        app.dependency_overrides.clear()

    checks = {
        "urgent_deadline_ranked_first": ranked[0]["opportunity"]["id"]
        == urgent["id"],
        "blocked_case_recovered_to_active": final_action["opportunity"]["status"]
        == "active",
        "evidence_execution_succeeded": completed_execution["state"] == "succeeded",
        "raw_evidence_absent_from_receipt": evidence
        not in json.dumps(first_execution),
        "execution_retry_returned_original": first_execution["id"]
        == retry_execution["id"],
        "notification_retry_returned_original": first_notification["id"]
        == retry_notification["id"],
        "notification_content_absent_from_receipt": notification_content
        not in json.dumps(first_notification),
        "notification_key_conflict_failed_closed": conflict_status == 409,
        "single_notification_memory_event": sum(
            "notification intent" in event["detail"] for event in memory
        )
        == 1,
    }
    return {
        "schema": "opportunity-memory-semifinal-benchmark/v1",
        "disclosure": "Synthetic benchmark; not customer, revenue, or production evidence.",
        "metrics": {
            "execution_attempts": 2,
            "unique_execution_plans": 1,
            "duplicate_execution_plans_suppressed": 1,
            "notification_attempts": 3,
            "unique_notification_intents": 1,
            "duplicate_notification_intents_suppressed": 1,
            "notification_conflicts_rejected": 1,
            "memory_events": len(memory),
        },
        "checks": checks,
        "passed": all(checks.values()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    receipt = run_benchmark()
    rendered = json.dumps(receipt, indent=2, sort_keys=True) + "\n"
    print(rendered, end="")
    if args.output:
        args.output.write_text(rendered)
    return 0 if receipt["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
