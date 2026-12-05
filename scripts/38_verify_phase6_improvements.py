"""Verify Phase 6 limitation-reduction evidence and operational contracts."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
EXPECTED_FIELDS = [
    "recorded_at_ist", "etf", "scheme_code", "isin", "source_url",
    "applicable_nav_date", "retrieval_timestamp_ist", "availability_status",
    "observed_nav_date", "observed_nav_value", "fallback_age_days",
    "decision_allowed", "source_file", "source_file_sha256", "notes",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


summary = json.loads((OUT / "Sparse_Event_Stability_Summary.json").read_text())
require(summary["status"] == "PASS", "sparse-event audit did not pass")
for fund in ("NIFTYBEES", "SBI ETF"):
    row = summary[fund]
    require(row["quarters"] == 12, f"unexpected quarter count for {fund}")
    require(row["quarters_flagged_unstable"] == 3, f"unexpected unstable count for {fund}")
    require(row["leave_one_year_out_leaders"].get("Gap ratio") == 3,
            f"gap ratio is not first in every leave-one-year-out check for {fund}")

template = ROOT / "data" / "raw" / "NAV_Availability_Log_Template.csv"
with template.open(newline="", encoding="utf-8") as handle:
    require(next(csv.reader(handle)) == EXPECTED_FIELDS, "NAV log template schema differs from logger")

paper = ROOT / "paper" / "main.pdf"
require(paper.is_file(), "paper/main.pdf is missing")
document = fitz.open(paper)
require(len(document) >= 5, "expected the readable expanded manuscript")
first_page = document[0]
require(round(first_page.rect.width) == 612 and round(first_page.rect.height) == 792,
        "paper must use the 17A-V2 US Letter page format")
abstract_hits = first_page.search_for("Abstract")
require(abstract_hits and abstract_hits[0].x0 < first_page.rect.width / 2 and abstract_hits[0].y0 > 180,
        "abstract must begin in the left column below the full-width author block")
metadata = document.metadata
require(metadata.get("title") == "An Explainable Early-Warning System for ETF Price-NAV Dislocations: A Leakage-Controlled Three-ETF Study",
        "paper PDF title metadata is stale")
require("Rohit Agarwal" in metadata.get("author", ""), "paper PDF author metadata is stale")
text = "\n".join(page.get_text() for page in document)
for forbidden in ("INSERT VERIFIED", "ADD VERIFIED", "[PLACEHOLDER]"):
    require(forbidden not in text, f"paper contains placeholder: {forbidden}")
require("all six fund-by-omitted-year comparisons" in text, "paper omits sparse-event finding")
require("BANKBEES changes both fund and tracked benchmark" in text, "paper omits executed third-ETF extension")

for required in [
    ROOT / "docs" / "NAV_RELEASE_LOGGING_PROTOCOL.md",
    ROOT / "docs" / "DATA_LICENSING_AND_REDISTRIBUTION.md",
    ROOT / "docs" / "THIRD_ETF_EXTENSION_PROTOCOL.md",
    ROOT / "docs" / "SPARSE_EVENT_STABILITY_RESULTS.md",
    ROOT / "figures" / "Sparse_Event_Quarterly_Audit.pdf",
]:
    require(required.is_file() and required.stat().st_size > 0, f"missing Phase 6 artifact: {required}")

print(json.dumps({
    "status": "PASS",
    "paper_pages": len(document),
    "paper_format": "US Letter, two columns, column-wise abstract",
    "sparse_event_checks": "6/6 gap-ratio leave-one-year-out leaders",
    "nav_log_schema_fields": len(EXPECTED_FIELDS),
}, indent=2))

