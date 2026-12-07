#!/usr/bin/env python3
"""Phase 2 of the alias mission: plan-final.md, on unused samples (hash prefix `aliasfinal:`).

Stages:
  select   the six samples in the plan's order (pooled constant, pooled possible, stratum 01122 constant,
           stratum 01122 possible, injection hosts, positive control), disjoint, each the first that qualify
           by hash with >= 50 filtered G rows (counted in DuckDB, checked in Python); one batched epoch read and
           one batched SpuriousSignal read. evidence/final-samples.json; light curves and diagnostics in
           tmp/cache/<study>/final-epochs.pkl.
  run      periods2 on every light curve; judgements of B0, SA, SB. evidence/final-nulls.jsonl,
           final-injections.jsonl, final-control.jsonl
  summary  the five adoption conditions per method and the reported tables. evidence/final-summary.json

Methods from `ultrastronomy.gaia_alias` (alias_baseline, SRule, alias_s); bounds from `ultrastronomy.binomial`
(alpha = 0.05/3). Row filters, magnitudes and robust scatter: the periods2 evaluation's `pilot.py`.
`periods2` unchanged. Credit: ESA/Gaia/DPAC.
"""

from __future__ import annotations

import hashlib
import json
import math
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "2026-12-07-gaia-dr4-periods2-evaluation"
sys.path.insert(0, str(EVAL))
import pilot  # noqa: E402  (sets BLAS threads to 1 before numpy)

import numpy as np  # noqa: E402

from ultrastronomy import data_paths, gaia_dr4, periods2  # noqa: E402
from ultrastronomy.binomial import clopper_pearson_lower, clopper_pearson_upper  # noqa: E402
from ultrastronomy.gaia_alias import SRule, alias_baseline, alias_s, on_comb  # noqa: E402

EVIDENCE = HERE / "evidence"
PREFIX = "aliasfinal:"
SEED = 20261210
ALPHA = 0.05 / 3
T_FAP = -3.0
MIN_POINTS = pilot.MIN_POINTS
MATCH_TOL = pilot.MATCH_TOL
STRATUM = "01122"
RULES = {"SA": SRule(4.0, 0.3, 3.0, missing_astro_ok=True), "SB": SRule(7.206, 0.3, 3.0, missing_astro_ok=True)}
METHODS = ["B0", "SA", "SB"]
DIAG = ["phot_g_scanangle_sig24", "phot_g_corr_ipd", "phot_g_corr_exf", "astro_scanangle_sig35"]
EPOCH_COLS = ["g_obs_time", "g_flux", "g_n_obs", "g_mag"]
CONTROL_TABLES = {  # plan order; a source in several tables keeps the first
    "VariRotationModulation": "best_rotation_period",
    "VariCepheid": "pf",
    "VariLongPeriodVariable": "1.0 / model_phot_frequency[1]",
    "VariEclipsingBinary": "1.0 / frequency",
}
N = {"pooled_constant": 10_000, "pooled_possible": 10_000, "stratum_constant": 10_000, "stratum_possible": 7_000,
     "hosts": 5_000, "control": 2_000}
LONG, SHORT = (8.0, 100.0), (0.1, 8.0)
AMP = (0.005, 0.3)
BANDS = [0.1, 0.3, 1, 3, 8, 20, 50, 100.0001]


def cache(name: str) -> Path:
    return data_paths.study_untracked_file(EVIDENCE, name)


def h(s: int) -> str:
    return hashlib.sha256(f"{PREFIX}{int(s)}".encode()).hexdigest()


def ub(k, n):
    return clopper_pearson_upper(int(k), int(n), alpha=ALPHA)


def lb(k, n):
    return clopper_pearson_lower(int(k), int(n), alpha=ALPHA)


# --- exclusions ---------------------------------------------------------------------------------


def ids_in(path: Path) -> set[int]:
    """Every source id in a JSON file (all-digit tokens of 15 or more characters), as design_diag_probe.py does."""
    txt = path.read_text()
    for ch in '[],"{}:':
        txt = txt.replace(ch, " ")
    return {int(t) for t in txt.split() if t.isdigit() and len(t) >= 15}


def exclusions() -> dict:
    used = set()
    per = {}
    for name in ("pilot-samples.json", "main-samples.json", "validation-samples.json"):
        s = ids_in(EVAL / "evidence" / name)
        per[name] = len(s)
        used |= s
    design = set(json.loads((EVIDENCE / "design-diag-probe.json").read_text())["design_ids"])
    cand = set(json.loads((EVAL / "evidence" / "pilot-samples.json").read_text())["exclusion"]["excluded_source_ids"])
    return {"ids": used | design | cand,
            "counts": {**per, "design_ids": len(design), "candidate_5arcsec": len(cand), "union": len(used | design | cand)}}


# --- selection ----------------------------------------------------------------------------------


def region_files(product: str, region: str | None) -> list[str]:
    base = gaia_dr4.default_root() / product / "data"
    pat = f"region={region}/sector_*/*.parquet" if region else "region=*/sector_*/*.parquet"
    return sorted(str(p) for p in base.glob(pat))


def ranked_flag(con, flag: str, region: str | None, depth: int | None) -> list[tuple[int, str, int]]:
    con.execute("DROP TABLE IF EXISTS pool")
    lim = "" if depth is None else f"LIMIT {int(depth)}"
    con.execute(
        f"CREATE TEMP TABLE pool AS SELECT source_id, sha256(? || source_id::VARCHAR) AS hk FROM read_parquet(?) "
        f"WHERE has_epoch_photometry AND phot_variable_flag = ? ORDER BY hk {lim}",
        [PREFIX, region_files("All-source/AllSourceFlags", region), flag])
    return count_rows(con, region)


def count_rows(con, region: str | None) -> list[tuple[int, str, int]]:
    cnt = dict(con.execute(
        "SELECT e.source_id, count(*) FROM read_parquet(?) e SEMI JOIN pool p ON e.source_id = p.source_id "
        "WHERE isfinite(e.g_obs_time) AND isfinite(e.g_flux) AND e.g_flux > 0 AND e.g_n_obs > 0 GROUP BY e.source_id",
        [region_files(gaia_dr4.EPOCH, region)]).fetchall())
    return [(int(s), hk, int(cnt.get(s, 0))) for s, hk in con.execute("SELECT source_id, hk FROM pool ORDER BY hk").fetchall()]


def ranked_control(con, epoch_regions: list[str]) -> tuple[list[tuple[int, str, int]], dict]:
    parts = []
    for tab, expr in CONTROL_TABLES.items():
        parts.append(f"SELECT source_id, ({expr})::DOUBLE AS p, '{tab}' AS tab, {len(parts)} AS ord "
                     f"FROM read_parquet({[*region_files(f'Variability/{tab}', None)]!r}) "
                     f"WHERE ({expr}) BETWEEN 8 AND 100")
    con.execute("DROP TABLE IF EXISTS ctl")
    con.execute("CREATE TEMP TABLE ctl AS " + " UNION ALL ".join(parts))
    rows = con.execute("SELECT source_id, p, tab, ord FROM ctl ORDER BY source_id, ord").fetchall()
    first: dict[int, dict] = {}
    for s, p, tab, o in rows:
        s = int(s)
        if s in first:
            first[s]["also_in"].append(tab)
            continue
        first[s] = {"table": tab, "p_pub": float(p), "also_in": []}
    first = {s: v for s, v in first.items() if gaia_dr4.region_of(s, epoch_regions) is not None}
    con.execute("DROP TABLE IF EXISTS pool")
    con.execute("CREATE TEMP TABLE pool AS SELECT unnest(?::BIGINT[]) AS source_id", [sorted(first)])
    con.execute("CREATE OR REPLACE TEMP TABLE pool AS SELECT source_id, sha256(? || source_id::VARCHAR) AS hk FROM pool", [PREFIX])
    sizes = {}
    for v in first.values():
        sizes[v["table"]] = sizes.get(v["table"], 0) + 1
    return count_rows(con, None), {"meta": first, "union_sizes_first_table": sizes}


def take(ranked, n, taken: set[int], exclude: set[int], strict: bool = True):
    out, scanned = [], 0
    for s, hk, k in ranked:
        scanned += 1
        if s in exclude or s in taken or k < MIN_POINTS:
            continue
        out.append({"source_id": s, "rank_hash": hk, "n_g_rows_sql": k})
        if len(out) >= n:
            break
    if strict and len(out) < n:
        raise RuntimeError(f"only {len(out)} of {n}; deepen the pool")
    return out, scanned


def stage_select() -> None:
    t0 = time.time()
    ex = exclusions()
    exclude = ex["ids"]
    con = pilot.connect()
    con.execute("SET preserve_insertion_order=false")
    some = [int(r[0]) for r in con.execute("SELECT DISTINCT source_id FROM read_parquet(?) LIMIT 20",
                                             [region_files("All-source/AllSourceFlags", "131")[:1]]).fetchall()]
    hash_ok = all(con.execute("SELECT sha256(? || ?::BIGINT::VARCHAR)", [PREFIX, s]).fetchone()[0] == h(s) for s in some)
    assert hash_ok and len(some) == 20
    epoch_regions = gaia_dr4._local_regions(gaia_dr4.default_root(), gaia_dr4.EPOCH)
    taken: set[int] = set()
    samples, scan = {}, {}
    margin = 1.03  # over-draw for the Python recheck of the row count

    def draw(name, ranked, n, strict=True):
        got, scanned = take(ranked, int(n * margin), taken, exclude, strict=False)
        if strict and len(got) < n:
            raise RuntimeError(f"{name}: only {len(got)} qualifying in the pool")
        samples[name] = got
        scan[name] = {"pool_ranked": len(ranked), "scanned_ranks": scanned, "drawn_incl_margin": len(got)}
        taken.update(x["source_id"] for x in got)
        print(name, scan[name], f"{time.time()-t0:.0f}s", flush=True)

    rc = ranked_flag(con, "NON_VARIABLE", None, 40_000)
    draw("pooled_constant", rc, N["pooled_constant"])
    rp = ranked_flag(con, "POSSIBLE", None, 40_000)
    draw("pooled_possible", rp, N["pooled_possible"])
    rsc = ranked_flag(con, "NON_VARIABLE", STRATUM, 30_000)
    draw("stratum_constant", rsc, N["stratum_constant"])
    rsp = ranked_flag(con, "POSSIBLE", STRATUM, None)  # every POSSIBLE source of the region
    scan["stratum_possible_pool"] = {"possible_with_epoch_in_region": len(rsp),
                                     "qualifying_ge_50_unexcluded": sum(1 for s, _, k in rsp if k >= MIN_POINTS and s not in exclude and s not in taken)}
    draw("stratum_possible", rsp, N["stratum_possible"], strict=False)
    draw("hosts", rc, N["hosts"])  # continues the pooled NON_VARIABLE ranking after the draws above
    rctl, cmeta = ranked_control(con, epoch_regions)
    draw("control", rctl, N["control"], strict=False)
    for x in samples["control"]:
        x.update(cmeta["meta"][x["source_id"]])
    scan["control_union_sizes_first_table_8_100d_in_epoch_regions"] = cmeta["union_sizes_first_table"]
    all_ids = sorted(taken)
    t1 = time.time()
    lcs = {int(d["source_id"]): d for d in gaia_dr4.epoch_photometry(all_ids, columns=EPOCH_COLS)}
    t_ep = time.time() - t1
    print(f"epoch rows of {len(lcs)} in {t_ep:.0f}s", flush=True)
    diag = {int(r["source_id"]): {k: (None if r[k] is None or (isinstance(r[k], float) and math.isnan(r[k])) else float(r[k]))
                                  for k in DIAG}
            for r in gaia_dr4.query_by_source_ids("SpuriousSignal", all_ids, columns=DIAG)}
    print(f"diagnostics of {len(diag)} in {time.time()-t0:.0f}s", flush=True)
    final = {}
    for name, got in samples.items():
        n_target = N[name]
        out, mism = [], []
        for x in got:
            s = x["source_id"]
            k = pilot.n_g_kept(lcs[s]) if s in lcs else 0
            if k != x["n_g_rows_sql"]:
                mism.append({"source_id": s, "sql": x["n_g_rows_sql"], "python": k})
            if k >= MIN_POINTS:
                out.append({**x, "n_g_kept": k, "region": gaia_dr4.region_of(s, epoch_regions)})
            if len(out) >= n_target:
                break
        final[name] = out
        scan[name]["n"] = len(out)
        scan[name]["sql_python_mismatches"] = mism
    assert all(x["region"] == STRATUM for k in ("stratum_constant", "stratum_possible") for x in final[k])
    keep = {x["source_id"] for v in final.values() for x in v}
    with cache("final-epochs.pkl").open("wb") as fh:
        pickle.dump({"lcs": {s: lcs[s] for s in keep}, "diag": {s: diag.get(s) for s in keep}}, fh)
    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
           "selection": {"rank": f"sha256('{PREFIX}' || source_id) ascending (hex)", "hash_check_20_ids": hash_ok,
                         "order": list(N), "disjoint": len(keep) == sum(len(v) for v in final.values()),
                         "exclusions": ex["counts"], "scan": scan,
                         "control_period_columns": CONTROL_TABLES,
                         "control_note": "union of the four tables, period 8-100 d, source in a local epoch region; "
                                         "a source in several tables is listed under the first in plan order",
                         "diagnostics_rows": sum(1 for s in keep if diag.get(s) is not None)},
           "epoch_read_seconds": round(t_ep, 1), "samples": final}
    (EVIDENCE / "final-samples.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"select done in {time.time()-t0:.0f}s; sizes {[len(v) for v in final.values()]}")


# --- run ----------------------------------------------------------------------------------------


def judge(r: dict | None, d: dict | None) -> dict:
    out = pilot.res(r)
    if out["f_best"] is None:
        return {**out, "on_comb": None, "alias": None}
    f = 1.0 / out["period"]
    out["on_comb"] = on_comb(f)
    out["alias"] = {"B0": alias_baseline(f), **{m: alias_s(f, d, rule) for m, rule in RULES.items()}}
    return out


def accepts(d) -> dict:
    return {m: rule.accepts(d) for m, rule in RULES.items()}


def stage_run(limit: int | None = None) -> None:
    S = json.loads((EVIDENCE / "final-samples.json").read_text())["samples"]
    if limit:
        S = {k: v[:limit] for k, v in S.items()}
    with cache("final-epochs.pkl").open("rb") as fh:
        C = pickle.load(fh)
    lcs, diag = C["lcs"], C["diag"]
    hdr = {"credit": "ESA/Gaia/DPAC", "search": "ultrastronomy.periods2.best_periods, unchanged",
           "rows": "PoC row filters (finite time, finite positive flux, g_n_obs > 0); mag -2.5 log10 flux, median subtracted",
           "methods": {"B0": "gaia_alias.alias_baseline", **{m: {"alias_s": r.as_dict()} for m, r in RULES.items()}},
           "alias": "True = judged an alias by the method", "seed": SEED}
    timing = {}
    # nulls
    t0 = time.time()
    nulls, calls = [], 0
    for name in ("pooled_constant", "pooled_possible", "stratum_constant", "stratum_possible"):
        for x in S[name]:
            sid = x["source_id"]
            t, m, ok = pilot.band_series(lcs[sid], "g")
            sig = pilot.robust_scatter(m)
            d = diag.get(sid)
            rec = {"sample": name, "source_id": sid, "region": x["region"], "n": int(len(t)),
                   "median_g": pilot.median_g(lcs[sid], ok), "robust_scatter": round(sig, 6), "diagnostics": d,
                   "rule_accepts": accepts(d)}
            if name == "pooled_constant":
                ent = [SEED, 1, sid & 0xFFFFFFFF, sid >> 32]
                noise = np.random.default_rng(np.random.SeedSequence(ent)).normal(0.0, sig, size=len(t))
                real, gauss = periods2.best_periods(t, [m, noise])
                rec["result"] = judge(real, d)
                rec["gaussian"] = {**judge(gauss, d), "seed_entropy": ent}
            else:
                rec["result"] = judge(periods2.best_period(t, m), d)
            calls += 1
            nulls.append(rec)
    timing["nulls"] = {"wall_s": round(time.time() - t0, 1), "calls": calls}
    print("nulls", timing["nulls"], flush=True)
    # injections
    t0 = time.time()
    injs, check = [], []
    for i, x in enumerate(S["hosts"]):
        sid = x["source_id"]
        t, m, ok = pilot.band_series(lcs[sid], "g")
        sig = pilot.robust_scatter(m)
        d = diag.get(sid)
        ent = [SEED, 3, sid & 0xFFFFFFFF, sid >> 32]
        rng = np.random.default_rng(np.random.SeedSequence(ent))
        P = np.concatenate([np.exp(rng.uniform(math.log(LONG[0]), math.log(LONG[1]), 2)),
                            np.exp(rng.uniform(math.log(SHORT[0]), math.log(SHORT[1]), 1))])
        A = np.exp(rng.uniform(math.log(AMP[0]), math.log(AMP[1]), 3))
        ph = rng.uniform(0, 2 * math.pi, 3)
        cols = m[None, :] + A[:, None] * np.sin(2 * math.pi * t[None, :] / P[:, None] + ph[:, None])
        out = periods2.best_periods(t, cols)   # each column is searched on its own (same grid, own mean and variance)
        if i < 20:  # check that column-wise equals one call per light curve
            sep = [periods2.best_period(t, cols[k]) for k in range(3)]
            check.append(all(a == b for a, b in zip(out, sep)))
        inj = []
        for k in range(3):
            j = judge(out[k], d)
            inj.append({"kind": "long" if k < 2 else "short", "p_inj": round(float(P[k]), 6), "amp_mag": round(float(A[k]), 6),
                        "phase": round(float(ph[k]), 6), "amp_over_scatter": round(float(A[k] / sig), 4) if sig > 0 else None,
                        **j, "outcome": pilot.classify(j["period"], float(P[k])) if j["period"] else "none"})
        injs.append({"source_id": sid, "region": x["region"], "n": int(len(t)), "median_g": pilot.median_g(lcs[sid], ok),
                     "robust_scatter": round(sig, 6), "diagnostics": d, "rule_accepts": accepts(d), "seed_entropy": ent,
                     "draw_order": "P long (2), P short (1), A (3), phase (3)", "injections": inj})
    timing["injections"] = {"wall_s": round(time.time() - t0, 1), "calls": len(injs),
                            "columnwise_equals_separate_first_20": all(check) and len(check) == min(20, len(injs))}
    print("injections", timing["injections"], flush=True)
    # control
    t0 = time.time()
    ctl = []
    for x in S["control"]:
        sid = x["source_id"]
        t, m, ok = pilot.band_series(lcs[sid], "g")
        d = diag.get(sid)
        j = judge(periods2.best_period(t, m), d)
        ctl.append({"source_id": sid, "table": x["table"], "also_in": x["also_in"], "p_pub": round(x["p_pub"], 6),
                    "region": x["region"], "n": int(len(t)), "median_g": pilot.median_g(lcs[sid], ok), "diagnostics": d,
                    "rule_accepts": accepts(d), **j, "outcome": pilot.classify(j["period"], x["p_pub"]) if j["period"] else "none"})
    timing["control"] = {"wall_s": round(time.time() - t0, 1), "calls": len(ctl)}
    print("control", timing["control"], flush=True)
    if limit:
        return
    pilot.write_jsonl(EVIDENCE / "final-nulls.jsonl", {**hdr, "gaussian": "pooled_constant only; one draw, 1.4826 MAD, "
                      "SeedSequence([20261210, 1, id & 0xffffffff, id >> 32]); searched in the same best_periods call as the "
                      "real magnitudes (columns independent)", "timing": timing["nulls"]}, nulls)
    pilot.write_jsonl(EVIDENCE / "final-injections.jsonl", {**hdr, "long_d": LONG, "short_d": SHORT, "amp_mag": AMP,
                      "timing": timing["injections"]}, injs)
    pilot.write_jsonl(EVIDENCE / "final-control.jsonl", {**hdr, "timing": timing["control"]}, ctl)


# --- summary ------------------------------------------------------------------------------------


def passes(r: dict, method: str, T: float = T_FAP) -> bool:
    """log10 FAP <= T and not judged an alias by the method."""
    return r["log10_fap"] is not None and r["log10_fap"] <= T and not r["alias"][method]


def ref_kind(p: float, pr: float) -> str | None:
    c = pilot.classify(p, pr)
    return None if c == "other" else c


def stage_summary() -> None:
    P = json.loads((EVAL / "evidence" / "pilot-summary.json").read_text())
    prefs = P["exp6"]["p_ref_list"]
    _, nulls = pilot.read_jsonl(EVIDENCE / "final-nulls.jsonl")
    _, injs = pilot.read_jsonl(EVIDENCE / "final-injections.jsonl")
    _, ctl = pilot.read_jsonl(EVIDENCE / "final-control.jsonl")
    sets = {"gaussian": [n["gaussian"] for n in nulls if n["sample"] == "pooled_constant"],
            "constant": [n["result"] for n in nulls if n["sample"] == "pooled_constant"],
            "possible": [n["result"] for n in nulls if n["sample"] == "pooled_possible"],
            "stratum_constant": [n["result"] for n in nulls if n["sample"] == "stratum_constant"],
            "stratum_possible": [n["result"] for n in nulls if n["sample"] == "stratum_possible"]}
    for v in sets.values():
        assert all(r["period"] is not None for r in v)
    inj = [{**i, "n": h_["n"], "median_g": h_["median_g"]} for h_ in injs for i in h_["injections"]]
    longs = [i for i in inj if i["kind"] == "long"]
    shorts = [i for i in inj if i["kind"] == "short"]

    def rec(i, m):
        return i["outcome"] == "match" and passes(i, m)

    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)", "alpha": ALPHA, "T": T_FAP,
           "N": {**{k: len(v) for k, v in sets.items()}, "long_injections": len(longs), "short_injections": len(shorts),
                 "control": len(ctl)}}
    # q per P_ref
    def q_table(method, set_names):
        per = []
        for pr in prefs:
            row = {"p_ref": pr}
            qs, qm, qh = [], [], []
            for sn in set_names:
                v = sets[sn]
                kinds = [ref_kind(r["period"], pr) for r in v if passes(r, method)]
                k = sum(1 for x in kinds if x)
                km = sum(1 for x in kinds if x == "match")
                kh = sum(1 for x in kinds if x == "harmonic")
                n = len(v)
                row[sn] = {"k": k, "N": n, "upper": ub(k, n), "k_match": km, "upper_match": ub(km, n),
                           "k_harmonic": kh, "upper_harmonic": ub(kh, n)}
                qs.append(ub(k, n)); qm.append(ub(km, n)); qh.append(ub(kh, n))
            row["q"], row["q_match"], row["q_harmonic"] = max(qs), max(qm), max(qh)
            per.append(row)
        return per

    pooled = ["gaussian", "constant", "possible"]
    strat = ["stratum_constant", "stratum_possible"]
    cond, qtabs = {}, {}
    for m in METHODS:
        k1 = sum(rec(i, m) for i in longs)
        c = {}
        c["1_long_recovery"] = {"k": k1, "N": len(longs), "rate": k1 / len(longs), "lower": lb(k1, len(longs)),
                                "threshold": ">= 0.20"}
        c["1_long_recovery"]["pass"] = c["1_long_recovery"]["lower"] >= 0.20
        cc = sum(1 for i in shorts if rec(i, "B0") and not rec(i, m))
        c["2_short_loss"] = {"k": cc, "N": len(shorts), "upper": ub(cc, len(shorts)), "threshold": "<= 0.02",
                             "pass": ub(cc, len(shorts)) <= 0.02}
        c3 = {}
        for sn in pooled:
            b = sum(1 for r in sets[sn] if passes(r, m) and r["alias"]["B0"])
            c3[sn] = {"k": b, "N": len(sets[sn]), "upper": ub(b, len(sets[sn])), "pass": ub(b, len(sets[sn])) <= 1e-3}
        c["3_false_positives"] = {**c3, "threshold": "<= 1e-3 in each", "pass": all(x["pass"] for x in c3.values())}
        qp = q_table(m, pooled)
        qs = q_table(m, strat)
        qtabs[m] = {"pooled": qp, "stratum": qs}
        n4 = sum(r["q"] <= 1e-3 for r in qp)
        n5 = sum(r["q"] <= 1e-3 for r in qs)
        c["4_q_pooled"] = {"n_p_ref_q_le_1e-3": n4, "of": len(prefs), "threshold": ">= 100", "pass": n4 >= 100,
                           "worst": sorted([{"p_ref": r["p_ref"], "q": r["q"], "k": {s: r[s]["k"] for s in pooled}} for r in qp],
                                           key=lambda x: -x["q"])[:8]}
        c["5_q_stratum_01122"] = {"n_p_ref_q_le_1e-3": n5, "of": len(prefs), "threshold": ">= 100", "pass": n5 >= 100,
                                  "N": {s: len(sets[s]) for s in strat},
                                  "worst": sorted([{"p_ref": r["p_ref"], "q": r["q"], "k": {s: r[s]["k"] for s in strat}} for r in qs],
                                                  key=lambda x: -x["q"])[:8]}
        c["all_pass"] = all(c[k]["pass"] for k in ("1_long_recovery", "2_short_loss", "3_false_positives", "4_q_pooled", "5_q_stratum_01122"))
        cond[m] = c
    out["conditions"] = cond
    met = [m for m in ("SA", "SB") if cond[m]["all_pass"]]
    adopted = max(met, key=lambda m: cond[m]["1_long_recovery"]["rate"]) if met else None
    out["adoption"] = {"meeting_all_five": met, "adopted": adopted or "none (B0 stays)",
                       "rule": "a method meeting all five; if both, the higher long-period recovery point estimate; else B0 stays"}
    out["q_tables"] = qtabs
    # q split summary
    out["q_split_summary"] = {m: {g: {"n_q_le_1e-3": {"either": sum(r["q"] <= 1e-3 for r in qtabs[m][g]),
                                                       "match": sum(r["q_match"] <= 1e-3 for r in qtabs[m][g]),
                                                       "harmonic": sum(r["q_harmonic"] <= 1e-3 for r in qtabs[m][g])}}
                                  for g in ("pooled", "stratum")} for m in METHODS}

    # recovery tables
    def rtab(rows, key, edges):
        res = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            sel = [i for i in rows if i[key] is not None and lo <= i[key] < hi]
            row = {"bin": [lo, hi], "n": len(sel)}
            for m in METHODS:
                k = sum(rec(i, m) for i in sel)
                kh = sum(i["outcome"] == "harmonic" and passes(i, m) for i in sel)
                row[m] = {"recovered": k, "frac": round(k / len(sel), 4) if sel else None, "harmonic": kh}
            res.append(row)
        return res
    out["recovery"] = {"by_period_band_d": rtab(inj, "p_inj", BANDS),
                       "by_amp_over_scatter_long": rtab(longs, "amp_over_scatter", [0, 0.5, 1, 2, 4, 8, 1e9]),
                       "by_amp_over_scatter_short": rtab(shorts, "amp_over_scatter", [0, 0.5, 1, 2, 4, 8, 1e9]),
                       "by_median_g_long": rtab(longs, "median_g", [0, 15, 17, 18, 19, 20, 30]),
                       "by_n_points_long": rtab(longs, "n", [50, 60, 70, 80, 100, 150, 10000]),
                       "injected_f_masked_by_periods2": sum(bool(periods2.masked(np.array([1 / i["p_inj"]]))[0]) for i in inj)}
    # false-positive rates
    fp = {}
    for sn, v in sets.items():
        blk = {"N": len(v)}
        for T in (-2.0, -3.0, -5.0):
            row = {}
            for m in METHODS:
                k = sum(passes(r, m, T) for r in v)
                row[m] = {"k": k, "rate": k / len(v), "upper": ub(k, len(v))}
            row["any_fap"] = sum(r["log10_fap"] <= T for r in v)
            blk[f"le_{T:g}"] = row
        fp[sn] = blk
    out["false_positive_rates"] = fp
    reg = {}
    for n_ in nulls:
        items = [("constant" if n_["sample"].endswith("constant") else "possible", n_["result"])]
        if n_["sample"] == "pooled_constant":
            items.append(("gaussian", n_["gaussian"]))
        for sn, r in items:
            key = f"{n_['region']}|{sn}"
            b = reg.setdefault(key, {"N": 0, **{f"{m}_le_{T:g}": 0 for m in METHODS for T in (-2.0, -3.0, -5.0)}})
            b["N"] += 1
            for m in METHODS:
                for T in (-2.0, -3.0, -5.0):
                    b[f"{m}_le_{T:g}"] += passes(r, m, T)
    out["false_positives_per_region_all_null_sets"] = dict(sorted(reg.items()))
    # positive control
    pc = {}
    for tab in CONTROL_TABLES:
        rows = [r for r in ctl if r["table"] == tab]
        blk = {"n": len(rows)}
        for m in METHODS:
            k = sum(r["outcome"] in ("match", "harmonic") and passes(r, m) for r in rows)
            km = sum(r["outcome"] == "match" and passes(r, m) for r in rows)
            blk[m] = {"recovered": k, "frac": round(k / len(rows), 4) if rows else None, "match_only": km}
        blk["any_method_match_or_harmonic_any_fap"] = sum(r["outcome"] in ("match", "harmonic") for r in rows)
        pc[tab] = blk
    out["positive_control"] = pc
    # acceptance fractions
    acc = {}
    groups = {"hosts": [h_["rule_accepts"] for h_ in injs], **{s: [n_["rule_accepts"] for n_ in nulls if n_["sample"] == s]
                                                               for s in ("pooled_constant", "pooled_possible", "stratum_constant", "stratum_possible")},
              "control": [r["rule_accepts"] for r in ctl]}
    for g, v in groups.items():
        acc[g] = {m: round(sum(x[m] for x in v) / len(v), 4) for m in RULES}
        acc[g]["n"] = len(v)
    diag_cov = {g: sum(1 for x in src if x["diagnostics"] is not None) for g, src in
                {"nulls": nulls, "hosts": injs, "control": ctl}.items()}
    out["rule_acceptance_fraction"] = acc
    out["diagnostics_row_present"] = diag_cov
    (EVIDENCE / "final-summary.json").write_text(json.dumps(out, indent=1) + "\n")
    show = {k: v for k, v in out.items() if k not in ("q_tables", "false_positives_per_region_all_null_sets")}
    print(json.dumps(show, indent=1))


if __name__ == "__main__":
    st = sys.argv[1]
    if st == "select":
        stage_select()
    elif st == "run":
        stage_run(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    elif st == "summary":
        stage_summary()
    else:
        raise SystemExit("stage: select | run [limit] | summary")
