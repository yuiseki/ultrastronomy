# Exploratory yield follow-up: patches p613–p621

- Date: 2026-12-06.
- Mode: retrospective exploratory description. A preliminary status scan had already shown no threshold flags in p613–p621; this motivated the audit and is not treated as a confirmatory hypothesis test.
- Inputs: only the canonical exploration registry. No light-curve values, external catalogue response bodies, network calls, or candidate-specific claims are used.
- Fixed slice: registry patch indices 613 through 621 inclusive, preserving registry order as the authoritative index.
- Measures: patch count, eligible r-band searches, raw threshold flags, post-triage candidate/rejection/survivor counts, recorded compute seconds and runtime coverage; aggregate by HEALPix partition.
- Derived rates: eligible searches per recorded compute hour and candidate records per recorded compute hour. Missing runtime is unavailable rather than zero. Patch sums are not unique-source counts.
- Interpretation: the slice was selected after its zero-flag outcome was visible. Rates are descriptive, selection-biased, and not population estimates or a prospective comparison. A single empty cone is evidence only that no rows were present in that searched cone under the local HATS query.
- Decision: do not alter `periods2`, thresholds, eligibility, or triage. Use the result only to describe recent yield and guide a separately planned, held-out target-selection comparison.
- Provenance: the reproduction script will record the exact registry SHA-256 and the fixed slice after this plan is committed.
