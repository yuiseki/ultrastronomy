# Pre-data amendment 01: periods2 minimum length

Committed after the Gaia metadata query and before any epoch-photometry retrieval.

The initial plan said to call `periods2.best_period` at 30 usable epochs. Source inspection shows the unchanged implementation returns `None` below `MIN_POINTS = 50`. To avoid recording a non-result as a search, execute it only at 50 or more usable G-band epochs spanning at least 100 days. The 30–49 point range is descriptive only (counts, span, phase coverage, robust scatter); no period is computed and no state transition is allowed. All other criteria remain as in `plan.md`.

This amendment corrects an implementation mismatch before reading the Gaia epoch product. It does not change targets, expected results, frequency mask, or interpretation thresholds based on any epoch data.
