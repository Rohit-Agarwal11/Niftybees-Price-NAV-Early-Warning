# Prospective NAV release logging protocol

Historical observation-level AMFI publication timestamps were not available for
the study period. They must therefore not be reconstructed from the regulatory
deadline or described as observed release times. This protocol converts that
limitation into a prospective evidence-collection process.

## What is recorded

For every intended ETF decision, record the applicable NAV date, actual
retrieval time in IST, status (`current`, `fallback`, `missing` or
`inconsistent`), observed NAV date/value, scheme code, ISIN, source URL and the
SHA-256 of any retained source file. A missing or inconsistent record suppresses
the decision. A fallback record remains explicitly labelled and never replaces
the original decision after a later NAV arrives.

## Command

```bash
python scripts/36_record_nav_availability.py \
  --etf NIFTYBEES --scheme-code 140084 --isin INF204KB14I2 \
  --source-url https://www.amfiindia.com/net-asset-value/nav-download \
  --applicable-nav-date 2026-12-03 \
  --retrieved-at 2026-12-03T22:45:00+05:30 \
  --status current --observed-nav-date 2026-12-03 --nav-value 285.41
```

The command appends to `data/operational/NAV_Availability_Log.csv`. The empty
template in `data/raw/NAV_Availability_Log_Template.csv` documents the schema
without pretending that retrospective timestamps were observed.

## Evidence boundary

Only rows recorded contemporaneously may be used to estimate real late-NAV
frequency. The existing preceding-complete-NAV results remain a stress scenario.
After enough prospective records exist, report the fraction current by the
decision cutoff, fallback age, suppressed decisions and performance separately
for current and fallback regimes.
