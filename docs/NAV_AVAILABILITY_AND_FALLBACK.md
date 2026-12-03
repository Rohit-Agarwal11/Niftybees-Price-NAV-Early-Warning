# NAV Availability and Fallback Procedure

## Historical limitation

The official AMFI series identifies the applicable date and NAV value but does
not provide a verified observation-level publication timestamp in the project
data. The stipulated 11 p.m. cutoff is therefore an operating assumption based
on the cited regulatory disclosure timeline. It is not evidence that every
historical NAV was available by that time.

## Operational decision rule

1. Query the official source at the documented cutoff and record the retrieval
   timestamp in India Standard Time.
2. Validate the scheme code, ISIN, applicable date and numeric NAV value.
3. If the current-date NAV is available and valid, run the primary model.
4. If it is unavailable, use verified prior complete NAV with the corrected fallback; mark the alert as a fallback result. Flag NAV older than the preceding market session and require review. If no verified fallback inputs exist, suppress the alert.
5. If the record is inconsistent, suppress the normal alert and create a manual
   data-quality review item.
6. When the current NAV later becomes available, record its timestamp and
   recompute the score for audit purposes; do not overwrite the original
   operational decision.

## Required log fields

The template in `data/raw/NAV_Availability_Log_Template.csv` records the
retrieval timestamp, source identity, availability status, fallback decision
and reason. Future observations can test the real frequency and effect of late
publication. Historical timestamps must not be invented or inferred from NAV
values alone.

## Interpretation

The delayed-NAV experiment is a stress test of information availability. It
does not estimate how frequently NAV publication was historically delayed.

The corrected two-fund scenario in script 31 preserves the market benchmark tracking-return feature. It supersedes the legacy script 16 classifier scenario. The actual-time log remains prospective and has no verified historical timestamps.
