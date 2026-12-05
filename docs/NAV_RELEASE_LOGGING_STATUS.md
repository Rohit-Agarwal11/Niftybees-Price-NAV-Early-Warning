# Prospective NAV availability log status

- Activation date: 5 December 2026
- Manuscript freeze date: 5 December 2026
- Eligible trading days elapsed after activation: 0
- Completed contemporaneous observation days: 0
- Availability records used as empirical evidence: 0

The append-only operational log has been initialized locally. It is intentionally
git-ignored because it can contain local source paths and exact operating
timestamps. Only observations recorded contemporaneously with
`scripts/36_record_nav_availability.py` may increase these counts. No historical
release timestamp has been reconstructed, and the zero count is not evidence
that NAVs were early, late or missing.

After each eligible decision day, the public status should report the number of
completed days and aggregate counts of `current`, `fallback`, `missing` and
`inconsistent` records. The manuscript should report an empirical availability
rate only after actual observations exist.
