# Third-ETF extension protocol

The present external validation uses two issuers but one benchmark, the NIFTY 50
TRI. A materially stronger breadth test requires a different benchmark. BANKBEES
is the preferred next candidate because it is a long-running, liquid Indian ETF
tracking the NIFTY Bank index.

No third-fund result is claimed until the following official records are
reconciled:

- NSE EQ-series market history for BANKBEES from 1 January 2021 onward;
- AMFI official NAV history with verified scheme code and ISIN;
- NIFTY Bank benchmark history for the same sessions;
- India VIX control data already used by the current design.

The label, 252-observation threshold, feature cutoff, purging, models,
hyperparameter grids, random seed, test years and paired uncertainty method must
be frozen before inspecting BANKBEES outcomes. The new fund should be reported
as a benchmark-transfer test, separately from the two-fund NIFTY 50 capacity
queue. Until these files are obtained, the limitation remains disclosed rather
than filled with proxy or synthetic observations.
