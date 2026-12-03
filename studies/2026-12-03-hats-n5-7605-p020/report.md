# Patch p020 result: ZTF DR24 HATS Npix 7605

## Scope and method

This search covered the committed cone centered at `(RA, Dec) = (285.500°, +3.900°)` with radius `0.20°` in partition `[5, 0, 7605]`. The published partition MD5 matched (`6c82650bdd6f6f2e990fcd7ac4cdfd1c`). The cone contained 4,687 r-band and 152 g-band source records; 206 r-band objects met the selection.

The sequential patch-20 threshold was `log10(FAP) < -9.937116510767055`. All 206 objects were searched in 895.8 seconds.

## Outcome

202 objects crossed the threshold; all were rejected by the pre-registered checks. One was matched to live VSX (`ZTFDR-488208100040045`). The remaining 201 failed local validation. The triage reasons overlap: 197 had a near-alias/schedule flag, 200 lacked a matching g-band period, and one had a brighter-neighbour blend flag. No object survived as unresolved, so the patch contributes no new-object claim.

The large flagged fraction is dominated by a repeated period near `0.199562 d`; the alias and cross-band screens rejected these signals before any novelty claim. Full per-object evidence is in `evidence/discovery-summary.json`. The 202 candidate histories pass `ultra candidates` validation.
