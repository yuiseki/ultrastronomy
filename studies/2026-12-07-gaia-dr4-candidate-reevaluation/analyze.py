#!/usr/bin/env python3
"""Gaia DR4 re-evaluation of the 111 exploration candidates (plan.md, fixed).

Inputs, read from git so that the run does not depend on the working tree:

- the 111 ids: `known_candidate_ids` of `studies/exploration-registry.json` at REGISTRY_COMMIT;
- per id: position, ZTF r period, log10 FAP, g-band result from the `flagged_objects` entry of the
  patch's `evidence/discovery-summary.json` at RECORDS_COMMIT; for ZTFDR-430213200005392 (HQ-001)
  from `HUMAN_QUEUE.md` (J2000 position) and the catflags0 report (periods); for
  ZTFDR-415210200007574 from `studies/2026-12-06-hats-n5-10239-p679/` (no position stated there);
- current scientific state: the latest history step, by time, over every `candidates.json`.

Gaia DR4 rows come only from the local store (`ultrastronomy.gaia_dr4`): one cone per physical
object on GaiaSource, then ONE batched query per catalogue product and ONE epoch-photometry query
over every source id collected. No external request is made.

The per-band period analysis is the PoC's (`studies/2026-12-07-gaia-dr4-poc/analyze.py`),
imported and called unchanged: `analyse_band`, `match_class`, `scan_flags`, `spurious_assessment`.

Gaia rows are cached (not committed: CC BY-NC 3.0 IGO) under tmp/cache/<study>/; `--refresh`
reads the store again. Writes evidence/objects.json and evidence/summary.json.
Credit: ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import pickle
import re
import subprocess
import sys
from pathlib import Path

import duckdb
import numpy as np

from ultrastronomy import data_paths, gaia_dr4
from ultrastronomy.hats_store import ang2pix_nest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
EVIDENCE = HERE / "evidence"
REGISTRY_COMMIT = "628b8b10fb6ae5dc0b31cca8b6ee1d00cc033cce"
RECORDS_COMMIT = "ae269f7ee12a56b8c64db0f420ba330ad253261c"

GROUP_RADIUS_ARCSEC = 1.5
PRIMARY_RADIUS_ARCSEC = 1.5
CONE_RADIUS_ARCSEC = 5.0

PRIORITY = {
    "p146 target (Gaia DR3 4281707018268524928)": {"ztf_ids": ["ZTFDR-488212400034592"], "dr3": 4281707018268524928},
    "p146 neighbour (Gaia DR3 4281707018265731072)": {"ztf_ids": [], "dr3": 4281707018265731072},
    "p660 ZTFDR-702215300023357": {"ztf_ids": ["ZTFDR-702215300023357"]},
    "p660 ZTFDR-1742207300014820": {"ztf_ids": ["ZTFDR-1742207300014820"]},
    "p660 ZTFDR-702215300026204": {"ztf_ids": ["ZTFDR-702215300026204"]},
}
# The PoC's objects: this study repeats them on local files.
POC_REPEAT = {
    "ZTFDR-430213200005392": "HQ-001", "ZTFDR-430213100003325": "HQ-002", "ZTFDR-430213100004619": "HQ-003",
    "ZTFDR-430212200004362": "HQ-004", "ZTFDR-598204100004979": "HQ-005",
}

# --- the PoC's analysis, imported unchanged ---------------------------------------------------

_spec = importlib.util.spec_from_file_location("poc_analyze", HERE.parent / "2026-12-07-gaia-dr4-poc" / "analyze.py")
poc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(poc)

# --- column choices (names from studies/2026-12-07-gaia-dr4-local-store/evidence/schemas.json) --

CONE_COLS = ["ref_epoch", "phot_g_mean_mag", "bp_rp", "pm", "pmra", "pmdec"]
FLAGS = ("All-source/AllSourceFlags", ["has_epoch_photometry", "phot_variable_flag", "phot_variable_score",
                                         "phot_variable_best_class"])
DR3X = ("Cross_match/Dr3Neighbourhood", ["dr3_source_id", "angular_distance", "magnitude_difference",
                                          "probable_match"])
SUMMARY_PRODUCT = "Variability/VariSummary"
CLASSIFIER = ("Variability/VariClassifierResult", ["classifier_name", "classifier_best_class_name",
                                                    "classifier_best_class_prob"])
SPURIOUS = ("SpuriousSignal", ["phot_g_n_obs", "phot_g_freq", "phot_g_freq_fap", "phot_g_scanangle_sig24",
                               "astro_scanangle_sig35", "phot_g_corr_ipd", "phot_g_corr_exf"])
# class table -> (columns, the plan's period column, how it becomes a period)
CLASS_TABLES = {
    "Variability/VariEclipsingBinary": (["frequency"], "frequency", "1/frequency"),
    "Variability/VariRotationModulation": (["best_rotation_period"], "best_rotation_period", "period"),
    "Variability/VariRrlyrae": (["pf", "p1_o"], "pf", "period"),
    "Variability/VariCepheid": (["pf", "p1_o"], "pf", "period"),
    "Variability/VariLongPeriodVariable": (["model_phot_frequency"], "model_phot_frequency", "1/frequency (list)"),
    "Variability/VariShortTimescale": (["frequency"], "frequency", "1/frequency"),
}
EPOCH_COLS = ["g_obs_time", "g_flux", "g_n_obs", "g_mag", "bp_obs_time", "bp_flux", "rp_obs_time", "rp_flux"]

SCHEMAS = json.loads((HERE.parent / "2026-12-07-gaia-dr4-local-store" / "evidence" / "schemas.json").read_text())


def _float32_columns(product: str) -> set[str]:
    return {c["name"] for c in SCHEMAS[product]["columns"] if c.get("type") == "FLOAT"}


def _summary_columns() -> list[str]:
    names = [c["name"] for c in SCHEMAS[SUMMARY_PRODUCT]["columns"]]
    return [n for n in names if n.startswith("in_vari_")] + ["num_selected_g_fov", "num_selected_bp", "num_selected_rp"]


# --- small helpers ----------------------------------------------------------------------------


def git_show(commit: str, path: str) -> str:
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True, text=True,
                          check=True).stdout


def git_ls(commit: str, prefix: str) -> list[str]:
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit, prefix], cwd=REPO, capture_output=True,
                         text=True, check=True).stdout
    return sorted(out.split())


def clean(v, float32: bool = False):
    """JSON-safe value: numpy scalars to Python, non-finite floats to None, float32 to 7 digits."""
    if isinstance(v, (list, tuple)):
        return [clean(x, float32) for x in v]
    if isinstance(v, np.generic):
        v = v.item()
    if isinstance(v, float):
        if not math.isfinite(v):
            return None
        return float(f"{v:.7g}") if float32 else v
    return v


def clean_row(row: dict, product: str) -> dict:
    f32 = _float32_columns(product) if product in SCHEMAS else set()
    return {k: clean(v, k in f32) for k, v in row.items()}


def sep_arcsec(ra1, dec1, ra2, dec2) -> float:
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    h = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((r2 - r1) / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(h)))) * 3600


def mean_position(points: list[tuple[float, float]]) -> tuple[float, float]:
    """Mean of unit vectors (safe across RA = 0)."""
    x = y = z = 0.0
    for ra, dec in points:
        r, d = math.radians(ra), math.radians(dec)
        x += math.cos(d) * math.cos(r)
        y += math.cos(d) * math.sin(r)
        z += math.sin(d)
    n = len(points)
    x, y, z = x / n, y / n, z / n
    ra = math.degrees(math.atan2(y, x)) % 360.0
    dec = math.degrees(math.atan2(z, math.hypot(x, y)))
    return round(ra, 7), round(dec, 7)


# --- inputs from committed records ------------------------------------------------------------


def load_ids() -> list[str]:
    reg = json.loads(git_show(REGISTRY_COMMIT, "studies/exploration-registry.json"))
    ids = list(reg["known_candidate_ids"])
    if len(ids) != 111 or len(set(ids)) != 111:
        raise SystemExit(f"expected 111 distinct ids, got {len(ids)} ({len(set(ids))} distinct)")
    return ids


def load_flagged(ids: list[str]) -> dict[str, dict]:
    want = set(ids)
    hits: dict[str, list[tuple[str, dict]]] = {}
    for f in git_ls(RECORDS_COMMIT, "studies"):
        if not f.endswith("evidence/discovery-summary.json"):
            continue
        d = json.loads(git_show(RECORDS_COMMIT, f))
        for o in d.get("flagged_objects") or []:
            if o.get("id") in want:
                hits.setdefault(o["id"], []).append((f, o))
    out = {}
    for i, entries in hits.items():
        f, o = entries[0]
        rec = {
            "id": i, "ra": o.get("ra"), "dec": o.get("dec"), "period_r": o.get("period_r"),
            "log10_fap_r": o.get("log10_fap_r"), "r_med": o.get("r_med"), "n_points_r": o.get("n_points_r"),
            "g_band": o.get("g_band"), "record": f,
            "discovery_summary_final_state": o.get("final_state"),
            "prior_literature_status": o.get("prior_literature_status"),
            "external_registration_status": o.get("external_registration_status"),
        }
        if len(entries) > 1:
            rec["other_records"] = [e[0] for e in entries[1:]]
            keys = {(e[1].get("ra"), e[1].get("dec"), e[1].get("period_r"), e[1].get("log10_fap_r")) for e in entries}
            rec["records_disagree"] = len(keys) > 1
        out[i] = rec
    return out


def load_hq001() -> dict:
    hq = git_show(RECORDS_COMMIT, "HUMAN_QUEUE.md")
    sec = hq[hq.index("### `HQ-001`"):]
    sec = sec[:sec.index("\n### ", 5)] if "\n### " in sec[5:] else sec
    m = re.search(r"\*\*J2000 Coordinates\*\*: `[^`]*` \(`([0-9.]+), ([+-]?[0-9.]+)`", sec)
    if not m:
        raise SystemExit("HQ-001 J2000 position not found in HUMAN_QUEUE.md")
    rep_path = "studies/2026-12-01-ztfdr-430213200005392-catflags0/report.md"
    rep = git_show(RECORDS_COMMIT, rep_path)

    def row(band_id: str):
        mm = re.search(rf"\| \w \(`{band_id}`\) \| \*\*`catflags == 0`\*\* \|[^\n]*\| \*\*([0-9.]+)\*\* \| \*\*(-[0-9.]+)\*\* \|",
                       rep)
        if not mm:
            raise SystemExit(f"catflags==0 row for {band_id} not found in {rep_path}")
        return float(mm.group(1)), float(mm.group(2))

    pr, fr = row("ZTFDR-430213200005392")
    pg, fg = row("ZTFDR-430113200003532")
    return {
        "id": "ZTFDR-430213200005392", "ra": float(m.group(1)), "dec": float(m.group(2)), "period_r": pr,
        "log10_fap_r": fr, "g_band": {"id": "ZTFDR-430113200003532", "period": pg, "log10_fap": fg},
        "record": f"HUMAN_QUEUE.md (HQ-001 J2000 position); {rep_path} (catflags == 0 periods)",
        "discovery_summary_final_state": None, "prior_literature_status": None, "external_registration_status": None,
    }


def load_p679() -> dict:
    base = "studies/2026-12-06-hats-n5-10239-p679"
    rep = git_show(RECORDS_COMMIT, f"{base}/report.md")
    m = re.search(r"`ZTFDR-415210200007574` crossed the r-band threshold at r=([0-9.]+), P=([0-9.]+) d, "
                  r"log10\(FAP\)=(-[0-9]+\.[0-9]+)", rep)
    if not m:
        raise SystemExit("p679 period not found in its report")
    term = json.loads(git_show(RECORDS_COMMIT, f"{base}/evidence/terminal-state.json"))
    return {
        "id": "ZTFDR-415210200007574", "ra": None, "dec": None, "period_r": float(m.group(2)),
        "log10_fap_r": float(m.group(3)), "r_med": float(m.group(1)), "g_band": None,
        "record": f"{base}/report.md; {base}/evidence/terminal-state.json (no position stated in any committed record)",
        "discovery_summary_final_state": None, "prior_literature_status": term.get("novelty_status"),
        "external_registration_status": None,
    }


def load_states(ids: list[str]) -> dict[str, dict]:
    """Latest history step by time over every candidates.json listing the id (ties: later file, later step)."""
    want = set(ids)
    steps: dict[str, list] = {}
    extra: dict[str, list] = {}
    for fi, f in enumerate(f for f in git_ls(RECORDS_COMMIT, "studies") if f.endswith("candidates.json")):
        d = json.loads(git_show(RECORDS_COMMIT, f))
        if isinstance(d, dict):
            d = d.get("candidates", [])
        for e in d:
            if e.get("id") not in want:
                continue
            if "catalogue_counterpart" in e:
                extra.setdefault(e["id"], []).append({"file": f, "catalogue_counterpart": e["catalogue_counterpart"]})
            for si, h in enumerate(e.get("history", [])):
                steps.setdefault(e["id"], []).append((h.get("at"), fi, si, f, h))
    out = {}
    for i in ids:
        s = steps.get(i, [])
        if not s:
            out[i] = {"scientific_state": None, "note": "no candidates.json lists this id"}
            continue
        s.sort(key=lambda x: (x[0], x[1], x[2]))
        at, _, _, f, h = s[-1]
        same_time = sorted({x[4]["state"] for x in s if x[0] == at})
        rec = {"scientific_state": h["state"], "at": at, "file": f, "n_candidates_files": len({x[3] for x in s})}
        if h.get("reason"):
            rec["reason"] = h["reason"]
        if len(same_time) > 1:
            rec["other_states_at_same_time"] = [x for x in same_time if x != h["state"]]
        if i in extra:
            rec["catalogue_counterpart"] = extra[i]
        out[i] = rec
    return out


# --- step 1: physical objects ------------------------------------------------------------------


def group_objects(recs: dict[str, dict]) -> tuple[list[dict], list[dict]]:
    with_pos = sorted(i for i, r in recs.items() if r["ra"] is not None and r["dec"] is not None)
    without = sorted(i for i, r in recs.items() if r["ra"] is None or r["dec"] is None)
    parent = {i: i for i in with_pos}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a_i, a in enumerate(with_pos):
        for b in with_pos[a_i + 1:]:
            if sep_arcsec(recs[a]["ra"], recs[a]["dec"], recs[b]["ra"], recs[b]["dec"]) <= GROUP_RADIUS_ARCSEC:
                parent[find(a)] = find(b)
    groups: dict[str, list[str]] = {}
    for i in with_pos:
        groups.setdefault(find(i), []).append(i)
    objects = []
    for members in groups.values():
        members = sorted(members)
        ref = min(members, key=lambda i: (recs[i]["log10_fap_r"], i))
        pref = recs[ref]["period_r"]
        ra, dec = mean_position([(recs[i]["ra"], recs[i]["dec"]) for i in members])
        conflicts = [{"id": i, "period_r": recs[i]["period_r"], "vs_p_ref": poc.match_class(recs[i]["period_r"], pref)}
                     for i in members if poc.match_class(recs[i]["period_r"], pref) == "no match"]
        objects.append({"object": ref, "ids": members, "ra": ra, "dec": dec, "p_ref_d": pref, "p_ref_from": ref,
                        "period_conflicts": conflicts})
    objects.sort(key=lambda o: o["object"])
    unpositioned = [{"object": i, "ids": [i], "ra": None, "dec": None, "p_ref_d": recs[i]["period_r"], "p_ref_from": i,
                     "period_conflicts": []} for i in without]
    return objects, unpositioned


# --- steps 2-4: Gaia rows from the local store --------------------------------------------------


def cone_fully_in_store(ra: float, dec: float, radius_deg: float, regions: list[str]) -> bool:
    pts = [(ra, dec)]
    cosd = max(math.cos(math.radians(dec)), 1e-6)
    for k in range(72):
        a = 2 * math.pi * k / 72
        pts.append((ra + radius_deg * math.sin(a) / cosd, max(-90.0, min(90.0, dec + radius_deg * math.cos(a)))))
    for x, y in pts:
        s = gaia_dr4._pixel_string_of_index(ang2pix_nest(12, x % 360.0, y), 12)
        if not any(s.startswith(r) for r in regions):
            return False
    return True


def batched(product: str, ids: list[int], columns: list[str], root: Path) -> dict:
    """One query per product over the ids its local regions hold; the rest reported."""
    local = gaia_dr4._local_regions(root, product)
    held = sorted(i for i in ids if gaia_dr4.region_of(i, local) is not None)
    not_local = sorted(set(ids) - set(held))
    rows = gaia_dr4.query_by_source_ids(product, held, root, columns) if held else []
    # for ids outside the local regions: does the official index list any file covering them?
    official = {}
    if not_local:
        idx = gaia_dr4.load_index(product, root)
        regs = sorted({e.region for e in idx})
        for i in not_local:
            official[i] = gaia_dr4.region_of(i, regs)
    return {"rows": [clean_row(r, product) for r in rows], "held": held, "not_local": not_local,
            "official_region_of_not_local": official}


def read_gaia(objects: list[dict], cache: Path, refresh: bool) -> dict:
    key = hashlib.sha256(json.dumps([(o["object"], o["ra"], o["dec"]) for o in objects]).encode()).hexdigest()
    if cache.exists() and not refresh:
        data = pickle.loads(cache.read_bytes())
        if data.get("key") == key:
            print(f"using cached Gaia rows {cache}", file=sys.stderr)
            return data
    root = gaia_dr4.default_root()
    src_regions = gaia_dr4._local_regions(root, gaia_dr4.SOURCE)
    cones = {}
    for o in objects:
        try:
            rows = gaia_dr4.cone(o["ra"], o["dec"], CONE_RADIUS_ARCSEC / 3600, root, CONE_COLS)
            cones[o["object"]] = {"status": "ok", "rows": [clean_row(r, "GaiaSource") for r in rows],
                                  "fully_in_store": cone_fully_in_store(o["ra"], o["dec"], CONE_RADIUS_ARCSEC / 3600,
                                                                        src_regions)}
        except gaia_dr4.NotInStore as exc:
            cones[o["object"]] = {"status": "not_in_store", "error": str(exc)}
        print(f"cone {o['object']}: {cones[o['object']]['status']} {len(cones[o['object']].get('rows', []))}",
              file=sys.stderr)
    ids = sorted({r["source_id"] for c in cones.values() for r in c.get("rows", [])})
    print(f"{len(ids)} sources within {CONE_RADIUS_ARCSEC}\"", file=sys.stderr)
    cat = {}
    for name, (product, cols) in {"flags": FLAGS, "dr3": DR3X, "classifier": CLASSIFIER, "spurious": SPURIOUS}.items():
        cat[name] = batched(product, ids, cols, root)
        print(f"{product}: {len(cat[name]['rows'])} rows", file=sys.stderr)
    cat["summary"] = batched(SUMMARY_PRODUCT, ids, _summary_columns(), root)
    for product, (cols, _, _) in CLASS_TABLES.items():
        cat[product] = batched(product, ids, cols, root)
        print(f"{product}: {len(cat[product]['rows'])} rows", file=sys.stderr)
    with_ep = sorted({r["source_id"] for r in cat["flags"]["rows"] if r.get("has_epoch_photometry")})
    print(f"epoch photometry for {len(with_ep)} sources (one query)", file=sys.stderr)
    epoch = {d["source_id"]: d for d in gaia_dr4.epoch_photometry(with_ep, root, EPOCH_COLS)} if with_ep else {}
    data = {"key": key, "cones": cones, "catalogue": cat, "epoch": epoch, "epoch_requested": with_ep}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_bytes(pickle.dumps(data))
    return data


# --- analysis -----------------------------------------------------------------------------------


def analyse_source(con, ep: dict, pref: float) -> dict:
    """The PoC's analyse_band on this source's rows, each band separately."""
    n = len(ep["transit_id"])
    cols = ["transit_id"] + EPOCH_COLS
    types = {"transit_id": "BIGINT", "g_n_obs": "INTEGER"}
    sel = ", ".join(f"unnest(?::{types.get(c, 'DOUBLE')}[]) AS {c}" for c in cols)
    vals = [[(None if v is None else v) for v in ep[c]] for c in cols]
    con.execute(f"CREATE OR REPLACE TEMP TABLE ep AS SELECT {sel}", vals)
    got = con.execute("SELECT count(*) FROM ep").fetchone()[0]
    if got != n:
        raise RuntimeError(f"epoch rows {got} != {n} for {ep['source_id']}")
    bands = {b: poc.analyse_band(con, "ep", set(cols), b, pref) for b in poc.BANDS}
    return json.loads(json.dumps(bands, default=clean), parse_constant=lambda c: None)


def class_periods(cat: dict, sid: int, pref: float) -> dict:
    out = {}
    for product, (cols, pcol, how) in CLASS_TABLES.items():
        name = product.split("/")[-1]
        b = cat[product]
        if sid in b["not_local"]:
            out[name] = {"status": ("no file of this product in the official index covers the source"
                                    if b["official_region_of_not_local"].get(sid) is None
                                    else "product region not in the local store")}
            continue
        rows = [r for r in b["rows"] if r["source_id"] == sid]
        if not rows:
            continue
        entries = []
        for r in rows:
            v = r.get(pcol)
            vals = v if isinstance(v, list) else [v]
            periods = []
            for x in vals:
                if x is None or not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0:
                    periods.append(None)
                else:
                    periods.append(round(1.0 / x, 7) if how.startswith("1/") else x)
            e = {pcol: v, "period_d": periods, "period_from": how,
                 "match_class_vs_p_ref": [None if p is None else poc.match_class(p, pref) for p in periods]}
            if "p1_o" in r:
                e["p1_o"] = r["p1_o"]
                e["p1_o_match_class_vs_p_ref"] = (None if not r["p1_o"] else poc.match_class(r["p1_o"], pref))
            entries.append(e)
        out[name] = entries
    return out


def catalogue_block(cat: dict, sid: int, pref: float, median_g: float | None) -> dict:
    def one(name):
        return [{k: v for k, v in r.items() if k != "source_id"} for r in cat[name]["rows"] if r["source_id"] == sid]

    flags = one("flags")
    cls = one("classifier")
    cls.sort(key=lambda r: (r.get("classifier_name") != "Ovr", r.get("classifier_name") or ""))
    summ = one("summary")
    spur = one("spurious")
    dr3 = sorted(one("dr3"), key=lambda r: (not r.get("probable_match"), r.get("dr3_source_id") or 0))
    cp = class_periods(cat, sid, pref)
    in_vari = sorted(k for s in summ for k, v in s.items() if k.startswith("in_vari_") and v)
    agree = [{"table": t, "period_d": p, "match_class": m}
             for t, es in cp.items() if isinstance(es, list)
             for e in es for p, m in zip(e["period_d"], e["match_class_vs_p_ref"]) if m in ("match", "harmonic")]
    agree_p1o = [{"table": t, "p1_o": e["p1_o"], "match_class": e["p1_o_match_class_vs_p_ref"]}
                 for t, es in cp.items() if isinstance(es, list) for e in es
                 if e.get("p1_o_match_class_vs_p_ref") in ("match", "harmonic")]
    f = flags[0] if flags else {}
    published_class = bool(f.get("phot_variable_best_class")) or bool(cls) or any(
        isinstance(es, list) and es for es in cp.values())
    ss = spur[0] if spur else None
    return {
        "dr3_neighbourhood": dr3,
        "dr3_probable_match_ids": [r["dr3_source_id"] for r in dr3 if r.get("probable_match")],
        "all_source_flags": f or None,
        "classifier": cls,
        "vari_summary": summ[0] if summ else None,
        "in_vari_true": in_vari,
        "class_table_periods": cp,
        "spurious_signal": poc.spurious_assessment(ss, median_g, pref) if ss else None,
        "publishes_variability_class": published_class,
        "class_table_period_agrees_with_p_ref": bool(agree),
        "class_table_period_agreements": agree,
        "first_overtone_period_agreements": agree_p1o,
    }


def g_class(bands: dict | None) -> str:
    if bands is None:
        return "no_epoch_photometry"
    g = bands["G"]
    if not g.get("evaluable"):
        return "too_few_points"
    return g["match_class"]


def build_object(o: dict, recs: dict, states: dict, gaia: dict, con) -> dict:
    pref = o["p_ref_d"]
    out = {"object": o["object"], "ids": o["ids"], "ra": o["ra"], "dec": o["dec"], "p_ref_d": pref,
           "p_ref_from": o["p_ref_from"], "period_conflicts": o["period_conflicts"],
           "inputs": {i: {k: v for k, v in recs[i].items() if k not in ("id",)} for i in o["ids"]}}
    rep = [POC_REPEAT[i] for i in o["ids"] if i in POC_REPEAT]
    if rep:
        out["repeat_of"] = {"study": "studies/2026-12-07-gaia-dr4-poc", "queue_items": rep}
    st = {i: states[i] for i in o["ids"]}
    out["unchanged_states"] = {
        "note": "copied from committed records; this study changes no state",
        "per_id": {i: {"scientific_state": st[i].get("scientific_state"), "scientific_state_record": st[i],
                       "novelty_recorded": recs[i].get("prior_literature_status"),
                       "external_registration_recorded": recs[i].get("external_registration_status"),
                       "in_registry_novelty_candidate_ids": i in gaia["registry_novelty"],
                       "in_registry_prior_reported_ids": i in gaia["registry_prior"]} for i in o["ids"]},
    }
    if o["ra"] is None:
        out["status"] = "no_position_in_committed_records"
        out["gaia_period"] = out["gaia_catalogue"] = out["attribution"] = None
        return out
    cone = gaia["cones"][o["object"]]
    if cone["status"] != "ok":
        out["status"] = "not_in_store"
        out["store_error"] = cone["error"]
        out["gaia_period"] = out["gaia_catalogue"] = out["attribution"] = None
        return out
    rows = cone["rows"]
    out["cone_fully_in_store"] = cone["fully_in_store"]
    primary = rows[0] if rows and rows[0]["dist_arcsec"] <= PRIMARY_RADIUS_ARCSEC else None
    out["status"] = "counterpart" if primary else "no_counterpart_within_1.5arcsec"
    out["primary_source_id"] = primary["source_id"] if primary else None
    cat = gaia["catalogue"]
    flags = {r["source_id"]: r for r in cat["flags"]["rows"]}
    sources, gp, gc = [], {}, {}
    for r in rows:
        sid = r["source_id"]
        role = "primary" if primary and sid == primary["source_id"] else "neighbour"
        src = {"source_id": sid, "role": role, "dist_arcsec": round(r["dist_arcsec"], 4),
               "phot_g_mean_mag": r.get("phot_g_mean_mag"), "bp_rp": r.get("bp_rp"), "pm": r.get("pm"),
               "pmra": r.get("pmra"), "pmdec": r.get("pmdec"), "ref_epoch": r.get("ref_epoch"),
               "has_epoch_photometry": (flags.get(sid) or {}).get("has_epoch_photometry")}
        bands = None
        if sid in gaia["epoch"]:
            bands = analyse_source(con, gaia["epoch"][sid], pref)
        elif src["has_epoch_photometry"]:
            raise RuntimeError(f"{sid}: has_epoch_photometry but no epoch rows returned")
        gp[str(sid)] = {"role": role, "bands": bands} if bands else {"role": role, "bands": None,
                                                                     "reason": "has_epoch_photometry is not true"}
        mg = bands["G"].get("median_g_mag_of_kept_rows") if bands else None
        gc[str(sid)] = {"role": role, **catalogue_block(cat, sid, pref, mg)}
        src["g_band_vs_p_ref"] = g_class(bands)
        src["bp_band_vs_p_ref"] = (bands["BP"].get("match_class") if bands and bands["BP"].get("evaluable")
                                   else None)
        src["rp_band_vs_p_ref"] = (bands["RP"].get("match_class") if bands and bands["RP"].get("evaluable")
                                   else None)
        src["g_scanning_law_flagged"] = (bands["G"]["scanning_law"]["flagged"] if bands and bands["G"].get("evaluable")
                                         else None)
        sources.append(src)
    out["gaia_period"] = gp
    out["gaia_catalogue"] = gc
    showing = [s for s in sources if s["g_band_vs_p_ref"] in ("match", "harmonic")]
    out["attribution"] = {
        "sources_within_5arcsec": sources,
        "sources_showing_p_ref_in_g": [{"source_id": s["source_id"], "role": s["role"], "g_class": s["g_band_vs_p_ref"],
                                        "phot_g_mean_mag": s["phot_g_mean_mag"], "dist_arcsec": s["dist_arcsec"]}
                                       for s in showing],
        "more_than_one_source_shows_p_ref": len(showing) > 1,
        "note": "when more than one source shows it, the brighter in G is not assumed to be the variable",
    }
    if primary:
        pc = gc[str(primary["source_id"])]
        out["primary_summary"] = {
            "g_class": g_class(gp[str(primary["source_id"])]["bands"]),
            "g_scanning_law_flagged": next(s["g_scanning_law_flagged"] for s in sources if s["role"] == "primary"),
            "publishes_variability_class": pc["publishes_variability_class"],
            "phot_variable_flag": (pc["all_source_flags"] or {}).get("phot_variable_flag"),
            "phot_variable_best_class": (pc["all_source_flags"] or {}).get("phot_variable_best_class"),
            "ovr_class": next((c["classifier_best_class_name"] for c in pc["classifier"]
                               if c.get("classifier_name") == "Ovr"), None),
            "class_table_period_agrees_with_p_ref": pc["class_table_period_agrees_with_p_ref"],
            "phot_g_freq_match_class_vs_p_ref": (pc["spurious_signal"] or {}).get("phot_g_period_match_class_vs_p_ref"),
        }
    return out


def poc_comparison(objects: list[dict]) -> list[dict]:
    a = json.loads((HERE.parent / "2026-12-07-gaia-dr4-poc" / "evidence" / "analysis.json").read_text())
    by_dr4 = {e["dr4"]: e for e in a["results"] if "dr4" in e and "bands" in e}
    out = []
    keys = ["n_kept", "best_period_d", "match_class", "periods2_log10_fap_not_interpreted"]
    for o in objects:
        for sid, gp in (o.get("gaia_period") or {}).items():
            e = by_dr4.get(int(sid))
            if e is None or not gp.get("bands"):
                continue
            for b, v in gp["bands"].items():
                pv = e["bands"][b]
                same = {k: pv.get(k) == v.get(k) for k in keys}
                rank = ((v.get("at_1_over_p_ref") or {}).get("rank_among_peaks"),
                        (pv.get("at_1_over_p_ref") or {}).get("rank_among_peaks"))
                out.append({"poc_label": e["label"], "object": o["object"], "source_id": int(sid), "band": b,
                            "poc_p_ref_d": e["p_ref_d"], "this_p_ref_d": o["p_ref_d"],
                            "this": {k: v.get(k) for k in keys}, "poc": {k: pv.get(k) for k in keys},
                            "rank_this_poc": list(rank), "identical": all(same.values()) and rank[0] == rank[1]})
    return out


def dump_lines(path: Path, items: list) -> None:
    path.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in items) + "\n]\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="read the local store again, ignoring the cache")
    args = ap.parse_args()
    ids = load_ids()
    recs = load_flagged(ids)
    missing = sorted(set(ids) - set(recs))
    expected_missing = ["ZTFDR-415210200007574", "ZTFDR-430213200005392"]
    if missing != expected_missing:
        raise SystemExit(f"ids without a flagged_objects entry: {missing}, plan expects {expected_missing}")
    recs["ZTFDR-430213200005392"] = load_hq001()
    recs["ZTFDR-415210200007574"] = load_p679()
    states = load_states(ids)
    objects, unpositioned = group_objects(recs)
    cache = data_paths.study_untracked_file(EVIDENCE, "gaia-rows.pickle")
    gaia = read_gaia(objects, cache, args.refresh)
    reg = json.loads(git_show(RECORDS_COMMIT, "studies/exploration-registry.json"))
    gaia["registry_novelty"] = set(reg.get("novelty_candidate_ids", []))
    gaia["registry_prior"] = set(reg.get("prior_reported_ids", []))
    con = duckdb.connect(":memory:")
    built = [build_object(o, recs, states, gaia, con) for o in objects + unpositioned]
    built.sort(key=lambda b: b["object"])
    EVIDENCE.mkdir(exist_ok=True)
    dump_lines(EVIDENCE / "objects.json", built)

    def count(pred):
        return sum(1 for b in built if pred(b))

    cp = [b for b in built if b["status"] == "counterpart"]
    g = {k: sorted(b["object"] for b in cp if b["primary_summary"]["g_class"] == k)
         for k in ("match", "harmonic", "no match", "too_few_points", "no_epoch_photometry")}
    consistent = sorted(b["object"] for b in cp if b["primary_summary"]["g_class"] == "match"
                        and b["primary_summary"]["g_scanning_law_flagged"] is False)
    neighbour_only = sorted(b["object"] for b in built if b.get("attribution")
                            and any(s["role"] == "neighbour" for s in b["attribution"]["sources_showing_p_ref_in_g"])
                            and not any(s["role"] == "primary" for s in b["attribution"]["sources_showing_p_ref_in_g"]))
    multi = sorted(b["object"] for b in built if b.get("attribution") and b["attribution"]["more_than_one_source_shows_p_ref"])
    summary = {
        "credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
        "plan": "studies/2026-12-07-gaia-dr4-candidate-reevaluation/plan.md",
        "registry_commit": REGISTRY_COMMIT, "records_commit": RECORDS_COMMIT,
        "method": {"analysis": "studies/2026-12-07-gaia-dr4-poc/analyze.py analyse_band, imported unchanged",
                   "group_radius_arcsec": GROUP_RADIUS_ARCSEC, "primary_radius_arcsec": PRIMARY_RADIUS_ARCSEC,
                   "cone_radius_arcsec": CONE_RADIUS_ARCSEC,
                   "gaia_consistent": "primary G band match_class == 'match' and not flagged by the scanning-law "
                                      "test (precession comb or 6 h spin); periods2 FAP not interpreted"},
        "n_ids": len(ids), "n_objects": len(built),
        "n_objects_with_more_than_one_id": count(lambda b: len(b["ids"]) > 1),
        "objects_with_period_conflicts": sorted(b["object"] for b in built if b["period_conflicts"]),
        "no_position_in_committed_records": sorted(b["object"] for b in built
                                                   if b["status"] == "no_position_in_committed_records"),
        "not_in_store": sorted(b["object"] for b in built if b["status"] == "not_in_store"),
        "cone_partly_outside_store": sorted(b["object"] for b in built if b.get("cone_fully_in_store") is False),
        "no_counterpart_within_1.5arcsec": sorted(b["object"] for b in built
                                                  if b["status"] == "no_counterpart_within_1.5arcsec"),
        "n_counterpart": len(cp),
        "primary_g_band": {k: len(v) for k, v in g.items()},
        "primary_g_band_objects": g,
        "gaia_consistent": consistent,
        "p_ref_in_g_only_in_a_neighbour": neighbour_only,
        "p_ref_in_g_in_more_than_one_source": multi,
        "primary_publishes_variability_class": sorted(b["object"] for b in cp
                                                      if b["primary_summary"]["publishes_variability_class"]),
        "primary_class_table_period_agrees": sorted(b["object"] for b in cp
                                                    if b["primary_summary"]["class_table_period_agrees_with_p_ref"]),
        "primary_phot_g_freq_match_or_harmonic": sorted(
            b["object"] for b in cp if b["primary_summary"]["phot_g_freq_match_class_vs_p_ref"] in ("match", "harmonic")),
        "n_sources_within_5arcsec": sum(len(b["attribution"]["sources_within_5arcsec"]) for b in built
                                        if b.get("attribution")),
        "n_sources_epoch_photometry": len(gaia["epoch"]),
        "repeat_of_poc": poc_comparison(built),
        "unchanged": "no scientific, novelty or external-registration state is changed by this study",
    }
    (EVIDENCE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    print(json.dumps({k: summary[k] for k in ("n_objects", "not_in_store", "no_counterpart_within_1.5arcsec",
                                              "primary_g_band", "gaia_consistent")}, indent=1))


if __name__ == "__main__":
    main()
