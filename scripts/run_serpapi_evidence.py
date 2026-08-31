import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from app.serpapi import SerpApiClient


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run one live SerpApi query and write a privacy-safe receipt."
    )
    parser.add_argument("query")
    parser.add_argument(
        "--engine", choices=("google", "google_news", "google_jobs"), default="google"
    )
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    result = SerpApiClient(os.environ["SERPAPI_API_KEY"]).discover(
        args.query, args.engine, args.limit
    )
    sources = [
        {
            "position": item.position,
            "title": item.title,
            "url": item.url,
            "url_sha256": hashlib.sha256(item.url.encode("utf-8")).hexdigest(),
        }
        for item in result.candidates
    ]
    receipt = {
        "provider": result.provider,
        "engine": result.engine,
        "query": result.query,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "candidate_count": len(sources),
        "sources": sources,
        "contains_api_key": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(sources)} source records to {args.output}")


if __name__ == "__main__":
    main()
