"""Audit before the alias mission: are Gaia G errors correlated between sources?

Uses data already read (exploratory use is allowed by the mission): the 10,000 `constant`
light curves of the validation study (epoch cache of that study, or the store) and their
positions from local GaiaSource.

1. Simultaneous residuals. For pairs of sources within 0.35 deg (half the field of view) in
   the same region, epochs closer than 2 minutes are the same scan. Residual
   r = (m - median m) / (1.4826 MAD). Per pair with >= 20 such epochs: Pearson correlation.
   Control: the same pairs with one source's residuals shifted cyclically by half its epochs
   (simultaneity broken, same values).
2. Clustering of false alarms. Counts of validation light curves with log10 FAP <= -3 per
   region against the binomial expectation from the region's share of the sample
   (chi-square statistic and a permutation p-value), for `constant` and `possible`.

Writes evidence/audit-correlation.json. Run from the repository root under the memory limit.
"""

from __future__ import annotations

import json
import math
import pickle
import random
from pathlib import Path

import numpy as np

from ultrastronomy import gaia_dr4
from ultrastronomy.data_paths import repo_tmp_dir

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation"
CACHE = repo_tmp_dir() / "cache" / EVAL.name / "evidence" / "validation-epochs.pkl"
REGIONS = json.loads((HERE.parent / "2026-12-07-gaia-dr4-local-store/regions.json").read_text())
REGIONS = REGIONS["regions"] if isinstance(REGIONS, dict) else REGIONS
SEP_DEG = 0.35
DT_D = 2.0 / 1440
MIN_COMMON = 20
SEED = 20261207


def residuals(rec):
    t = np.asarray(rec["g_obs_time"], float)
    f = np.asarray(rec["g_flux"], float)
    n = np.asarray([x or 0 for x in rec["g_n_obs"]])
    k = np.isfinite(t) & np.isfinite(f) & (f > 0) & (n > 0)
    t, m = t[k], -2.5 * np.log10(f[k])
    med = np.median(m)
    s = 1.4826 * np.median(np.abs(m - med))
    if not s > 0:
        return None
    o = np.argsort(t)
    return t[o], ((m - med) / s)[o]


def common(ta, ra, tb, rb):
    j = np.searchsorted(tb, ta)
    xa, xb = [], []
    for i, jj in enumerate(j):
        best = None
        for c in (jj - 1, jj):
            if 0 <= c < len(tb) and abs(tb[c] - ta[i]) <= DT_D:
                if best is None or abs(tb[c] - ta[i]) < abs(tb[best] - ta[i]):
                    best = c
        if best is not None:
            xa.append(ra[i])
            xb.append(rb[best])
    return np.asarray(xa), np.asarray(xb)


def corr(x, y):
    if len(x) < MIN_COMMON or np.std(x) == 0 or np.std(y) == 0:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def clustering(lines, sample, region_of):
    n_by, k_by = {}, {}
    for r in lines:
        if r["sample"] != sample:
            continue
        res = r[sample] if sample in r else next(v for v in r.values() if isinstance(v, dict) and "log10_fap" in v)
        reg = region_of[r["source_id"]]
        n_by[reg] = n_by.get(reg, 0) + 1
        k_by[reg] = k_by.get(reg, 0) + (res["log10_fap"] <= -3)
    N, K = sum(n_by.values()), sum(k_by.values())

    def chi2(kb):
        return sum((kb.get(g, 0) - K * n_by[g] / N) ** 2 / (K * n_by[g] / N) for g in n_by if K * n_by[g] / N > 0)

    obs = chi2(k_by)
    rng = random.Random(SEED)
    labels = [g for g in n_by for _ in range(n_by[g])]
    ge = 0
    for _ in range(2000):
        pick = rng.sample(range(N), K)
        kb = {}
        for i in pick:
            kb[labels[i]] = kb.get(labels[i], 0) + 1
        ge += chi2(kb) >= obs
    return {"n": N, "k_fap_le_-3": K, "per_region": {g: [n_by[g], k_by.get(g, 0)] for g in sorted(n_by)},
            "chi2": round(obs, 3), "permutation_p": round((ge + 1) / 2001, 4)}


def main() -> None:
    lines = [json.loads(x) for x in (EVAL / "evidence/validation-null.jsonl").read_text().splitlines()[1:]]
    const_ids = [r["source_id"] for r in lines if r["sample"] == "constant"]
    all_ids = [r["source_id"] for r in lines]
    epochs = pickle.loads(CACHE.read_bytes())
    pos = {r["source_id"]: (r["ra"], r["dec"]) for r in
           gaia_dr4.query_by_source_ids(gaia_dr4.SOURCE, const_ids, columns=["ra", "dec"])}
    region_of = {s: gaia_dr4.region_of(s, REGIONS) for s in all_ids}

    res = {s: residuals(epochs[s]) for s in const_ids}
    no_pos = [s for s in const_ids if s not in pos]
    ids = [s for s in const_ids if res[s] is not None and s in pos]
    by_reg = {}
    for s in ids:
        by_reg.setdefault(region_of[s], []).append(s)
    pairs = []
    for reg, ss in by_reg.items():
        xyz = np.array([[math.cos(math.radians(pos[s][1])) * math.cos(math.radians(pos[s][0])),
                         math.cos(math.radians(pos[s][1])) * math.sin(math.radians(pos[s][0])),
                         math.sin(math.radians(pos[s][1]))] for s in ss])
        cmin = math.cos(math.radians(SEP_DEG))
        for i in range(len(ss)):
            d = xyz[i + 1:] @ xyz[i]
            for j in np.nonzero(d >= cmin)[0]:
                pairs.append((ss[i], ss[i + 1 + j]))
    obs, ctl, ncommon = [], [], []
    for a, b in pairs:
        ta, ra = res[a]
        tb, rb = res[b]
        xa, xb = common(ta, ra, tb, rb)
        c = corr(xa, xb)
        if c is None:
            continue
        obs.append(c)
        ncommon.append(len(xa))
        c2 = corr(xa, np.roll(xb, len(xb) // 2))
        ctl.append(c2)
    obs, ctl = np.array(obs), np.array([x for x in ctl if x is not None])

    def desc(x):
        return {"n_pairs": int(len(x)), "mean": round(float(x.mean()), 4), "median": round(float(np.median(x)), 4),
                "frac_gt_0.3": round(float((x > 0.3).mean()), 4), "frac_gt_0.5": round(float((x > 0.5).mean()), 4),
                "p90": round(float(np.quantile(x, 0.9)), 4)}

    out = {
        "definition": __doc__,
        "constant_without_gaiasource_row": len(no_pos),
        "pairs_within_sep": len(pairs),
        "median_common_epochs": int(np.median(ncommon)) if ncommon else 0,
        "simultaneous": desc(obs) if len(obs) else None,
        "control_shifted": desc(ctl) if len(ctl) else None,
        "clustering_constant": clustering(lines, "constant", region_of),
        "clustering_possible": clustering(lines, "possible", region_of),
    }
    (HERE / "evidence").mkdir(exist_ok=True)
    (HERE / "evidence/audit-correlation.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "definition"}, indent=1))


if __name__ == "__main__":
    main()
