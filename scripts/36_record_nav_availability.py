"""Append an auditable NAV-availability observation for prospective operation.

This logger does not infer historical publication times.  It records what was
actually visible to the operator at a stated retrieval time, preserving the
distinction between current NAV, fallback NAV and a suppressed decision.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOG = ROOT / "data" / "operational" / "NAV_Availability_Log.csv"
FIELDS = [
    "recorded_at_ist", "etf", "scheme_code", "isin", "source_url",
    "applicable_nav_date", "retrieval_timestamp_ist", "availability_status",
    "observed_nav_date", "observed_nav_value", "fallback_age_days",
    "decision_allowed", "source_file", "source_file_sha256", "notes",
]
IST = ZoneInfo("Asia/Kolkata")


def parse_aware(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("retrieval timestamp must include an explicit UTC offset")
    return parsed.astimezone(IST)


def sha256(path: Path | None) -> str:
    if path is None:
        return ""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--etf", required=True, choices=["NIFTYBEES", "SBINIFTY50", "BANKBEES"])
    parser.add_argument("--scheme-code", required=True)
    parser.add_argument("--isin", required=True)
    parser.add_argument("--source-url", required=True)
    parser.add_argument("--applicable-nav-date", required=True, help="YYYY-MM-DD expected for the decision")
    parser.add_argument("--retrieved-at", required=True, help="ISO timestamp with offset, e.g. 2026-12-03T22:45:00+05:30")
    parser.add_argument("--status", required=True, choices=["current", "fallback", "missing", "inconsistent"])
    parser.add_argument("--observed-nav-date", default="")
    parser.add_argument("--nav-value", type=float)
    parser.add_argument("--source-file", type=Path)
    parser.add_argument("--notes", default="")
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    args = parser.parse_args()

    applicable = datetime.fromisoformat(args.applicable_nav_date).date()
    retrieved = parse_aware(args.retrieved_at)
    observed = datetime.fromisoformat(args.observed_nav_date).date() if args.observed_nav_date else None

    if args.status in {"current", "fallback"} and (observed is None or args.nav_value is None):
        parser.error("current/fallback records require --observed-nav-date and --nav-value")
    if args.status == "current" and observed != applicable:
        parser.error("current status requires observed NAV date to equal applicable NAV date")
    if args.status == "fallback" and observed >= applicable:
        parser.error("fallback status requires an older observed NAV date")
    if args.status in {"missing", "inconsistent"} and args.nav_value is not None:
        parser.error("missing/inconsistent status cannot carry a NAV value")
    if args.source_file and not args.source_file.is_file():
        parser.error(f"source file does not exist: {args.source_file}")

    age = (applicable - observed).days if observed else ""
    allowed = args.status in {"current", "fallback"}
    row = {
        "recorded_at_ist": datetime.now(IST).isoformat(timespec="seconds"),
        "etf": args.etf,
        "scheme_code": args.scheme_code,
        "isin": args.isin,
        "source_url": args.source_url,
        "applicable_nav_date": applicable.isoformat(),
        "retrieval_timestamp_ist": retrieved.isoformat(timespec="seconds"),
        "availability_status": args.status,
        "observed_nav_date": observed.isoformat() if observed else "",
        "observed_nav_value": "" if args.nav_value is None else f"{args.nav_value:.10g}",
        "fallback_age_days": age,
        "decision_allowed": int(allowed),
        "source_file": str(args.source_file) if args.source_file else "",
        "source_file_sha256": sha256(args.source_file),
        "notes": args.notes,
    }

    args.log.parent.mkdir(parents=True, exist_ok=True)
    exists = args.log.exists()
    with args.log.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow(row)
    print(f"Recorded {args.status} NAV observation for {args.etf} at {retrieved.isoformat()} -> {args.log}")


if __name__ == "__main__":
    main()
