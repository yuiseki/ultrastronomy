# ZTF DR24 HATS Exploration Ledger (Novelty-First Breadth-First)

- **Exploration strategy**: Priority-based breadth-first search prioritizing candidates with no prior variability/period/classification reports for the scarce first AAVSO VSX submission slot.
- **Last updated**: `2026-12-01T11:53:43Z`
- **Total patches recorded**: `3`
- **Cumulative stars searched**: `1755`
- **Cumulative Bonferroni threshold**: `log10_fap < -9.0`
- **Unique surviving candidate IDs (all)**: `1`
- **High-novelty candidates (no prior report in searched catalogues)**: `0`
- **Prior-reported candidates (scientific state preserved, deprioritized for first VSX slot)**: `1`

| Patch ID | Partition | Center (RA, Dec) | Radius | Algorithm | Filter | Searched | Patch Thr. | Cum. N | Flagged | Novelty | Prior-Rep. | Status |
|---|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| `hats-n5-7831-p001` | `(5,0,7831)` | `(244.2661, +0.7008)` | `0.15°` | `periods2` | `catflags & 32768 == 0 (subsequently verified catflags == 0)` | 346 | `-8.0` | 346 | 9 | 0 | 1 | `completed` |
| `hats-n5-7831-p002` | `(5,0,7831)` | `(244.8000, +1.2000)` | `0.20°` | `periods2` | `catflags == 0` | 771 | `-8.0` | 1117 | 12 | 0 | 0 | `completed` |
| `hats-n5-7831-p003` | `(5,0,7831)` | `(245.3500, +1.6500)` | `0.22°` | `periods2` | `catflags == 0` | 638 | `-8.0` | 1755 | 3 | 0 | 0 | `completed` |
