# Exploratory partition-wide r-band quality inventory plan

- **Date:** 2026-12-06.
- **Question:** Does the p651 neighborhood's lack of per-source clean r-band epochs reflect only local ZTF coverage, or is the whole newly acquired partition sparse under the frozen pipeline's quality requirements?
- **Scope:** One existing local HATS light-curve partition only: `[Norder=5, Dir=10000, Npix=10728]`, `filterid=2`. No download, no other partition, and no external API request.
- **Procedure:** Stream each row's time, magnitude, error, and catflags lists; count finite non-null epochs, epochs with `catflags == 0` and `hmjd < 61041`, per-source counts ≥20 and ≥100, and per-source median magnitudes in [15.5,18.2]. Also report aggregate counts in 0.2° spatial bins. Do not calculate periods/FAP, inspect variable candidates, or output source IDs or raw light curves.
- **Interpretation:** This is a post-hoc exploratory data-quality inventory prompted by p650/p651's zero eligible r-band result. It can guide whether another cone in this same partition is worth searching, but it is not a preregistered science result, an all-sky performance estimate, or evidence of an algorithm defect.
- **Reproduction and resources:** `reproduce.py` reads the exact local partition through `ULTRA_HATS_DIR`; run only under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Aggregate output excludes IDs and measurement values.

This plan is committed before the partition-wide quality inventory.
