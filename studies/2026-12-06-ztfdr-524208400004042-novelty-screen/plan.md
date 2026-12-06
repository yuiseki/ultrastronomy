# Targeted novelty and identity screen: p670 survivor

## Frozen target

- ZTF DR24 object: `ZTFDR-524208400004042`
- ICRS: RA 177.0140076°, Dec +10.4166985°
- Exploratory ZTF periods: r 5.787146 d (419 epochs, log10 FAP −15.373); clean g counterpart 5.782324 d (361 epochs, log10 FAP −2.64).
- Current state remains candidate / scientifically unresolved / novelty `insufficiently_checked` / external registration `not_submitted`.

## Question and scope

Check for previously catalogued variable or identified source associations, and retrieve Gaia DR3 positional identity and variability metadata. This is a targeted, post-selection screen. It does not establish discovery priority, independent period recovery, or absence from the literature.

## Fixed requests

1. AAVSO VSX API cone, radius 60 arcsec, one request, 20 s timeout.
2. CfA SIMBAD TAP cone, radius 15 arcsec, one request, 30 s timeout.
3. ESA Gaia DR3 TAP cone, radius 5 arcsec, one request, 45 s timeout; retrieve source ID, position, variable flag, epoch-photometry availability, G magnitude and RUWE only.

Responses are capped at 2 MB and summarized locally. Record request parameters, timestamp, HTTP status, response SHA-256 and relevant positional matches; do not retain raw response bodies or unrelated catalogue rows in Git. No retry or endpoint substitution.

## Explicit exclusions / stopping rules

- Do not call VizieR in this study. The repository's `studies/LEDGER_ISSUES.md` records recent incomplete VizieR responses and a current service incident; repeated endpoint attempts have not yielded a complete unrestricted inventory. This does not mean VizieR is unavailable now and does not count as a negative catalogue result. Reconsider only after a documented service-status change and a separate plan for a materially different bounded route.
- No ATLAS submission: current novelty gate is unmet. No TESS, ASAS-SN, Pan-STARRS, or other photometry is fetched here; independent time-series validation requires its own preregistered plan after this identity screen.
- No VSX submission, catalogue edit, candidate promotion, or algorithm change.

## Interpretation fixed in advance

A positional match is reported with offset and available type/metadata; ambiguous matches remain ambiguous. A zero-row result from these three services leaves novelty `insufficiently_checked` because all-catalogue VizieR coverage and literature review remain incomplete. Gaia `phot_variable_flag` is catalogue metadata, not recovery of the locked ZTF period. Scientific support, novelty, external registration and human action remain separate states.

## Reproducibility

This plan and `screen.py` must be committed before the requests. Run the script once under the repository's `systemd-run` memory, swap and CPU limits. Preserve failures as outcomes; do not retry the same endpoints in this study.
