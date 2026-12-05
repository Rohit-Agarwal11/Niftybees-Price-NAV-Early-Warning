# Original download instructions

Official-source redistribution and local reproduction rules are documented in `docs/DATA_LICENSING_AND_REDISTRIBUTION.md`. The NAV availability CSV in this directory is a schema template only. Real prospective observations should be appended with `scripts/36_record_nav_availability.py`; do not backfill timestamps that were not recorded contemporaneously.

The repository contains the cleaned official extracts in `data/processed/` so the analysis can be reproduced without repeatedly querying public websites. If the raw source files are downloaded again, retain them unchanged in this directory and record the download date.

## 1. NIFTYBEES market data

Publisher: National Stock Exchange of India.

Page: https://www.nseindia.com/report-detail/eq_security

Select security **Nippon India ETF Nifty 50 BeES / NIFTYBEES**, series **EQ**, and download annual ranges because the website normally limits one request to approximately one year. Required period: 01-Jan-2021 through 16-Nov-2026.

Required fields: symbol, series, date, previous close, open, high, low, last, close, average price, traded quantity, turnover, trades, deliverable quantity and delivery percentage.

## 2. NIFTYBEES NAV

Publisher: Association of Mutual Funds in India.

Page: https://www.amfiindia.com/net-asset-value/nav-download

Fund house: Nippon India Mutual Fund. Scheme: Nippon India ETF Nifty 50 BeES. Scheme code: **140084**. ISIN: **INF204KB14I2**. Download the history in smaller date blocks if the site restricts the maximum range.

## 3. SBI Nifty 50 ETF external-validation data

Market publisher: National Stock Exchange of India. Download yearly EQ-series
files from the same security-wise page used above. The historical NSE symbol is
**SETFNIF50** through 29-Oct-2026 and the current symbol is **SBINIFTY50** from
30-Oct-2026; script 22 retains both source symbols and assigns one canonical ETF
identity. Required period: 01-Jan-2021 through 16-Nov-2026.

NAV publisher: Association of Mutual Funds in India. Scheme: **SBI ETF Nifty
50**; scheme code **135106**; ISIN **INF200KA1FS1**. The two untouched AMFI
Excel downloads in `sbinifty50_nav/` cover 2021–2024 and 2025–16-Nov-2026.

## 4. NIFTY 50

Publisher: NSE Indices.

Page: https://www.niftyindices.com/reports

Download historical price-return index data for **NIFTY 50** for each calendar year from 2021 through 2026. Required fields: date, open, high, low and close.

## 5. India VIX

Publisher: National Stock Exchange of India.

Page: https://www.nseindia.com/reports-indices-historical-index-data

Choose **India VIX** and download annual ranges from 2021 through 2026. Required fields: date, open, high, low, close, previous close, change and percentage change.

## Integrity checks after downloading

- Never manually replace a missing observation with zero.
- Preserve original filenames and original downloaded copies.
- Confirm dates are unique within each source.
- Confirm scheme code, ISIN, symbol and series before merging.
- Keep source-zero VIX values flagged; do not silently impute them.

## 6. BANKBEES prespecified third-ETF validation

Market publisher: National Stock Exchange of India. Download six annual EQ
security files for symbol **BANKBEES** covering 01-Jan-2021 through 16-Nov-2026.
The NSE quote export contains price, volume, value and trade count but no
delivery fields; the third-ETF analysis therefore validates the frozen
transparent rule rather than changing classifier inputs.

NAV publisher: Association of Mutual Funds in India. Fund house: Nippon India
Mutual Fund. Scheme: **Nippon India ETF Nifty Bank BeES**; scheme code
**140087**; ISIN **INF204KB15I9**. Download successive periods of at most 90
days. Script 41 uses only exact scheme-code rows. The original AMFI reports are
large; their hashes are recorded in `bankbees_nav/source_audit.json`, while the
committed filtered CSV retains all 1,451 exact scheme rows.

Benchmark publisher: NSE Indices. Download six annual NIFTY BANK price-return
index files over the same period. Confirm the `Index Name` field is exactly
`NIFTY BANK` before merging.
