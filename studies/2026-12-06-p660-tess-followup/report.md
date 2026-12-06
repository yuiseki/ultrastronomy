# p660 TESS independent follow-up: archive access inconclusive

## Question and frozen scope

The preregistered targets were the p660 position groups A (RA 70.11562°, Dec +42.70620°, ZTF period 0.15448 d; two nearly coincident ZTF IDs counted as one provisional source) and B (RA 70.04070°, Dec +42.62114°, ZTF period 0.161547 d). Plan `07a81c2` was committed before querying the MAST coverage service or reading any TESS product. It specified a 5 arcsec cone, limited product retrieval, and per-sector `periods2` matching criteria.

## Outcome

TESS coverage could not be determined. The initial two-target query did not produce an evidence file. A controlled target-A retry returned a MAST JSON status of `ERROR`; a single diagnostic request for the same target then timed out while reading the response. No TESS product was downloaded or read. These outcomes are service/API failures, not evidence that either target lacks TESS observations.

## State and next action

No candidate state changed. The three p660 records remain scientifically unresolved and novelty remains `insufficiently_checked`. This study establishes neither independent support nor rejection. The MAST request script and sanitized failure evidence are retained; do not repeat the same query pattern until the service condition or request method changes. A distinct, documented data route may be considered later. No ATLAS request or external catalogue action was made.
