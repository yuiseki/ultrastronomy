# HATS exploratory search p661

## Result

The preregistered cone searched 103 eligible clean ZTF DR24 r-band light curves. Two crossed the patch threshold `log10(FAP) < -12.653897`; one failed the frozen local alias/g-band triage, and one remains `unresolved`:

| ZTF DR release object | RA (deg) | Dec (deg) | r | r period (d) | r log10(FAP) | g period (d) | g log10(FAP) | State |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ZTFDR-702211200046320` | 70.3076935 | +42.1845245 | 16.1447 | 0.888228 | −24.298 | 0.8882 | −11.947 | unresolved; novelty incomplete |
| `ZTFDR-702211200007368` | 70.3164825 | +42.1159325 | 17.1043 | 0.124828 | −14.173 | 0.113921 | −1.304 | rejected: alias/schedule and g mismatch |

The surviving signal has 894 clean r points and 502 clean g points. The second raw flag has 894 r points and 498 g points; the g period does not match. These are ZTF series, not independent validation. The survivor's novelty is `insufficiently_checked`: this run was deliberately offline and made no external catalogue requests. It is not eligible for an ATLAS request or a claim of being unknown.

## Frozen plan and execution

Plan and reproduction script were committed as `ffd9987` before reading the target cone's HATS time series. The geometry-only grid selection chose the center RA 70.28°, Dec +42.14° with radius 0.06°; center and 72 perimeter samples map to Npix 363, and the registry overlap test with 0.005° margin is clear. This is a targeted gap search, not a random sample.

The cone contained 647 r-band and 186 g-band catalogue rows before eligibility filtering. The locked selection was `filterid=2`, `catflags == 0`, HMJD < 61041, at least 100 clean r epochs and median r 15.5–18.2. At patch index 661 and 103 eligible curves the sequential threshold was −12.653897; the cumulative threshold remained −10.0 after 59,540 searches. Runtime was 533.3 seconds, exit code 0, inside the required 8 GiB / 400% CPU scope using the explicit local HATS directory. `ULTRA_OFFLINE=1` prevented all external requests.

## Interpretation and next checks

This patch adds one unresolved periodic ZTF signal to the candidate follow-up queue; it does not establish a new variable star. Complete the VSX, SIMBAD and unrestricted VizieR novelty checks before requesting ATLAS or ranking it as a high-novelty object. If it survives those checks, plan an independent survey time-series test before reading those data. Machine-readable values and the per-source period results are in `evidence/discovery-summary.json` and `evidence/checkpoint.json`; candidate history is in `candidates.json`.
