# ZTF DR24 HATS Exploration Ledger (Novelty-First Breadth-First)

- **Exploration strategy**: Priority-based breadth-first search prioritizing candidates with no prior variability/period/classification reports for the scarce first AAVSO VSX submission slot.
- **Last updated**: `2026-12-03T06:51:46Z`
- **Total patches recorded**: `35`
- **Cumulative stars searched**: `18263`
- **Cumulative Bonferroni threshold**: `log10_fap < -10.0`
- **Unique surviving candidate IDs (all)**: `23`
- **High-novelty candidates (no prior report in searched catalogues)**: `6`
- **Prior-reported candidates (scientific state preserved, deprioritized for first VSX slot)**: `4`

| Patch ID | Partition | Center (RA, Dec) | Radius | Algorithm | Filter | Searched | Patch Thr. | Cum. N | Flagged | Novelty | Prior-Rep. | Status |
|---|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| `hats-n5-7831-p001` | `(5,0,7831)` | `(244.2661, +0.7008)` | `0.15°` | `periods2` | `catflags & 32768 == 0 (subsequently verified catflags == 0)` | 346 | `-8.0` | 346 | 9 | 0 | 1 | `completed` |
| `hats-n5-7831-p002` | `(5,0,7831)` | `(244.8000, +1.2000)` | `0.20°` | `periods2` | `catflags == 0` | 771 | `-8.0` | 1117 | 12 | 0 | 0 | `completed` |
| `hats-n5-7831-p003` | `(5,0,7831)` | `(245.3500, +1.6500)` | `0.22°` | `periods2` | `catflags == 0` | 638 | `-8.0` | 1755 | 3 | 0 | 0 | `completed` |
| `hats-n5-7831-p004` | `(5,0,7831)` | `(243.9000, +1.5500)` | `0.35°` | `periods2` | `catflags == 0, r=[13.5,17.8]` | 833 | `-8.0` | 2588 | 11 | 0 | 1 | `completed` |
| `hats-n5-7831-p005` | `(5,0,7831)` | `(244.6500, +1.9500)` | `0.35°` | `periods2` | `catflags == 0, r=[13.5,18.0]` | 1032 | `-9.0` | 3620 | 28 | 0 | 0 | `completed` |
| `hats-n5-7831-p006` | `(5,0,7831)` | `(245.5500, +0.7500)` | `0.35°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 1042 | `-9.0` | 4662 | 3 | 2 | 0 | `completed` |
| `hats-n5-7831-p007` | `(5,0,7831)` | `(244.8500, +0.3800)` | `0.35°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 872 | `-8.0` | 5534 | 27 | 1 | 0 | `completed` |
| `hats-n5-7831-p008` | `(5,0,7831)` | `(243.6000, +1.0000)` | `0.25°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 721 | `-8.0` | 6255 | 3 | 0 | 0 | `completed` |
| `hats-n5-7831-p009` | `(5,0,7831)` | `(245.9000, +1.3000)` | `0.25°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 374 | `-8.0` | 6629 | 2 | 0 | 0 | `completed` |
| `hats-n5-7832-p010` | `(5,0,7832)` | `(239.0700, -1.2100)` | `0.55°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 1868 | `-9.0` | 8497 | 11 | 1 | 1 | `completed` |
| `hats-n5-7832-p011` | `(5,0,7832)` | `(238.0000, -1.2000)` | `0.45°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 1003 | `-9.0` | 9500 | 7 | 1 | 0 | `completed` |
| `hats-n5-7832-p012` | `(5,0,7832)` | `(239.0000, -0.2000)` | `0.45°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 688 | `-8.0` | 10188 | 4 | 0 | 0 | `completed` |
| `hats-n5-7832-p013` | `(5,0,7832)` | `(240.1000, -1.2000)` | `0.45°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 671 | `-8.0` | 10859 | 6 | 1 | 1 | `completed` |
| `hats-n5-7832-p014` | `(5,0,7832)` | `(239.0000, -2.3000)` | `0.25°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 167 | `-9.5` | 11026 | 1 | 0 | 0 | `completed` |
| `hats-n5-7832-p015` | `(5,0,7832)` | `(238.5000, -1.9000)` | `0.25°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 217 | `-9.7` | 11243 | 0 | 0 | 0 | `completed` |
| `hats-n5-7831-p016` | `(5,0,7831)` | `(244.3000, +1.1000)` | `0.20°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 544 | `-10.2` | 11787 | 9 | 0 | 0 | `completed` |
| `hats-n5-7832-p017` | `(5,0,7832)` | `(239.5000, -2.0000)` | `0.25°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 242 | `-9.9` | 12029 | 1 | 0 | 0 | `completed` |
| `hats-n5-363-p018` | `(5,0,363)` | `(70.5000, +42.3000)` | `0.15°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 663 | `-10.4` | 12692 | 8 | 0 | 0 | `completed` |
| `hats-n5-10943-p019` | `(5,10000,10943)` | `(191.2000, -32.4000)` | `0.20°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 0 | `-7.6` | 12692 | 0 | 0 | 0 | `completed` |
| `hats-n5-7605-p020` | `(5,0,7605)` | `(285.5000, +3.9000)` | `0.20°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 206 | `-9.9` | 12898 | 202 | 0 | 0 | `completed` |
| `hats-n5-363-p021` | `(5,0,363)` | `(70.8000, +42.6000)` | `0.10°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 374 | `-10.2` | 13272 | 5 | 0 | 0 | `completed` |
| `hats-n5-363-p022` | `(5,0,363)` | `(71.9000, +44.7000)` | `0.10°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 609 | `-10.5` | 13881 | 9 | 0 | 0 | `completed` |
| `hats-n5-363-p023` | `(5,0,363)` | `(71.0000, +44.0000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 300 | `-10.2` | 14181 | 6 | 0 | 0 | `completed` |
| `hats-n5-363-p024` | `(5,0,363)` | `(71.0000, +43.0000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 316 | `-10.3` | 14497 | 3 | 0 | 0 | `completed` |
| `hats-n5-363-p025` | `(5,0,363)` | `(71.0000, +42.8000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 344 | `-10.3` | 14841 | 3 | 0 | 0 | `completed` |
| `hats-n5-363-p026` | `(5,0,363)` | `(70.9000, +43.2000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 307 | `-10.3` | 15148 | 2 | 0 | 0 | `completed` |
| `hats-n5-363-p027` | `(5,0,363)` | `(71.3000, +43.2000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 323 | `-10.4` | 15471 | 5 | 0 | 0 | `completed` |
| `hats-n5-363-p028` | `(5,0,363)` | `(71.7000, +43.2000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 303 | `-10.4` | 15774 | 1 | 0 | 0 | `completed` |
| `hats-n5-363-p029` | `(5,0,363)` | `(72.1000, +43.2000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 302 | `-10.4` | 16076 | 10 | 0 | 0 | `completed` |
| `hats-n5-363-p030` | `(5,0,363)` | `(70.1000, +43.2000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 432 | `-10.6` | 16508 | 8 | 0 | 0 | `completed` |
| `hats-n5-363-p031` | `(5,0,363)` | `(70.1000, +43.4000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 419 | `-10.6` | 16927 | 3 | 0 | 0 | `completed` |
| `hats-n5-363-p032` | `(5,0,363)` | `(70.5000, +43.4000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 288 | `-10.5` | 17215 | 3 | 0 | 0 | `completed` |
| `hats-n5-363-p033` | `(5,0,363)` | `(71.5000, +43.4000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 329 | `-10.6` | 17544 | 5 | 0 | 0 | `completed` |
| `hats-n5-363-p034` | `(5,0,363)` | `(70.3000, +43.6000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 364 | `-10.6` | 17908 | 0 | 0 | 0 | `completed` |
| `hats-n5-363-p035` | `(5,0,363)` | `(71.5000, +43.6000)` | `0.08°` | `periods2` | `catflags == 0, r=[15.5,18.2]` | 355 | `-10.7` | 18263 | 0 | 0 | 0 | `completed` |
