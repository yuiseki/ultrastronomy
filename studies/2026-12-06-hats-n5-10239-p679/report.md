# HATS exploratory patch p679 — interrupted follow-up

## Plan and execution

The frozen plan (`plan.md`) selected a non-overlapping cone in local ZTF DR24 HATS partition `[5, 10000, 10239]`, with offline-only novelty handling. It specified sequential patch index k=678. The committed script completed its periodic search over 25 eligible light curves and produced one threshold flag (patch threshold -12.061039).

## Result

`ZTFDR-415210200007574` crossed the r-band threshold at r=17.24, P=0.564526 d, log10(FAP)=-48.80. The script reached its external-validation branch, which is only reached after the local alias, brighter-neighbour and clean g-band period-match checks pass. The log then shows it stopped because `ULTRA_OFFLINE=1` had no cached VSX response. No external request was sent. The novelty inventory and independent validation were not completed.

This is an unresolved lead, not a new-object claim. The machine registry records this as an interrupted in-progress trial so its 25 tested curves remain in the sequential trial accounting; it is not counted as a completed patch. The frozen plan and reproduction script are unchanged.

## Failure analysis

The automatic plan generator correctly described offline behavior, but the copied reproduction template treated an uncached response as a fatal error rather than a skipped check. This implementation mismatch is being fixed for future generated plans. p679 is not being rerun with live catalogues because that would contradict its preregistered offline plan.
