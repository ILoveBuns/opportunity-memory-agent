from pathlib import Path
import re
from xml.etree import ElementTree

from scripts.run_semifinal_benchmark import run_benchmark


def test_semifinal_benchmark_proves_synthetic_closed_loop() -> None:
    receipt = run_benchmark()

    assert receipt["passed"] is True
    assert receipt["schema"] == "opportunity-memory-semifinal-benchmark/v1"
    assert "Synthetic benchmark" in receipt["disclosure"]
    assert receipt["metrics"] == {
        "execution_attempts": 2,
        "unique_execution_plans": 1,
        "duplicate_execution_plans_suppressed": 1,
        "notification_attempts": 3,
        "unique_notification_intents": 1,
        "duplicate_notification_intents_suppressed": 1,
        "notification_conflicts_rejected": 1,
        "memory_events": 6,
    }
    assert all(receipt["checks"].values())


def test_semifinal_benchmark_receipt_is_deterministic() -> None:
    assert run_benchmark() == run_benchmark()


def test_semifinal_package_includes_benchmark_receipt_and_runner() -> None:
    script = Path("make_goai_semifinal_package.sh").read_text()
    assert "scripts/run_semifinal_benchmark.py" in script
    assert "GOAI_SEMIFINAL_BENCHMARK.json" in script


def test_semifinal_demo_is_bounded_and_matches_current_evidence() -> None:
    demo = Path("GOAI_SEMIFINAL_DEMO_SCRIPT.md").read_text()
    sections = re.findall(r"## (\d+):(\d{2})–(\d+):(\d{2})", demo)
    ranges = [
        (int(start_m) * 60 + int(start_s), int(end_m) * 60 + int(end_s))
        for start_m, start_s, end_m, end_s in sections
    ]

    assert ranges[0][0] == 0
    assert all(current[1] == following[0] for current, following in zip(ranges, ranges[1:]))
    assert ranges[-1][1] <= 240
    for phrase in (
        "SYNTHETIC DEMO · IN-MEMORY",
        "Approval-gated execution loop",
        "Deduplicated notification intent",
        "notification content",
        "scripts/run_semifinal_benchmark.py",
        "passed: true",
        "不发送也不声称外部消息已经送达",
    ):
        assert phrase in demo

    package_script = Path("make_goai_semifinal_package.sh").read_text()
    assert "GOAI_SEMIFINAL_DEMO_SCRIPT.md" in package_script


def test_semifinal_architecture_matches_authority_and_privacy_boundaries() -> None:
    architecture = Path("assets/goai-semifinal-architecture.svg")
    ElementTree.parse(architecture)
    contents = architecture.read_text()
    for phrase in (
        "Append-only memory",
        "Deterministic ranker",
        "Advisory brief",
        "Human approval",
        "SHA-256 verify",
        "CockroachDB durable state",
        "Notification intent receipt",
        "Synthetic benchmark receipt",
        "no delivery claim",
        "No automatic payment",
    ):
        assert phrase in contents

    proposal = Path("GOAI_SEMIFINAL_PROPOSAL.md").read_text()
    demo = Path("GOAI_SEMIFINAL_DEMO_SCRIPT.md").read_text()
    package_script = Path("make_goai_semifinal_package.sh").read_text()
    assert "assets/goai-semifinal-architecture.svg" in proposal
    assert "assets/goai-semifinal-architecture.svg" in demo
    assert "assets/goai-semifinal-architecture.svg" in package_script
