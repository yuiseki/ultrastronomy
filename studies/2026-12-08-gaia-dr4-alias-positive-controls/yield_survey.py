"""Yield of positive controls for SA's external validity, before any Gaia evaluation.

Positive controls are stars whose 8-100 d period was established by a survey other than Gaia,
from the local catalogue store (`studies/2026-12-08-variable-star-catalogue-store/`). This survey
reads, from Gaia DR4, only positions, proper motions, reference epochs, G magnitudes (GaiaSource)
and the number of usable G epochs (EpochPhotometry, counted, not analysed). It reads no Gaia
variability flag, class, period, SpuriousSignal diagnostic or SA judgement.

Rules (fixed in this script):

- Entries with a period in [8, 100] d: Chen+2020 table2 (`Per`, ZTF); II/366 (`Per`, ASAS-SN V);
  Christy+2023 (`P`, ASAS-SN g); Heinze+2018 (`fp-lngfitper` if in range, else `fp-period`; ATLAS;
  classes `dubious`, `IRR`, `STOCH` left out); Hattori+2025 (`Prot-ZTF-r` as ZTF and `Prot-TESS` as
  TESS, two entries). Survey families: ZTF, ASAS-SN (V and g together), ATLAS, TESS.
- In one of the local Gaia DR4 regions: the 13 of the local store and the 7 of `regions-added.json`
  (level-12 pixel of the catalogue position).
- Counterpart: the brightest DR4 source within the family's match radius (ZTF 1.5", ATLAS 2",
  ASAS-SN 5", Hattori 1.0" on its Gaia DR3 position), positions propagated with Gaia proper
  motion from the DR4 reference epoch to 2016.0, plus |pm| x 3 yr for the unknown catalogue epoch.
  For ASAS-SN and ATLAS entries its G must be within 3 mag of the catalogue magnitude (large pixels;
  very red stars differ by more than 2 mag between V or r and G, so ZTF and Hattori entries, matched
  within 1.5" and 1.0", are not checked).
- Blending: no other DR4 source within the blend radius (ZTF 3", ATLAS 6", ASAS-SN 16", Hattori 3")
  brighter than G_counterpart + 1.
- Gaia usable: at least 50 G epochs after the PoC row filters.
- Left out: sources within 5" of the 110 exploration candidates; the SA design sample
  (`design_ids` of `studies/2026-12-07-gaia-dr4-alias-judgement/evidence/design-diag-probe.json`).
- Per Gaia source, entries are combined. Two entries of different catalogues whose periods agree
  to 1e-6 (relative) are flagged as a possible transcription and not counted as independent.
  Agreement: within 2 %, or a factor 2 when any entry is an eclipsing binary. Tier A: periods
  agree across at least two families. Tier B: one family only, and not ATLAS alone (ATLAS-only
  periods in 8-100 d crowd 20-32 d, a likely lunar-month systematic; ATLAS counts only when another
  family agrees). Conflict: entries disagree; left out and counted.
- Type: rotation (Chen `BYDra`, `RSCVN`; ASAS-SN `ROT`; Hattori), rotation-uncertain (II/366
  `ROT:`), eclipsing (`EW`, `EA`, `EB`, ATLAS `CBF`, `CBH`, `DBF`, `DBH`), pulsating (`RR*`,
  `DSCT`, `HADS`, `CEP*`, `DCEP*`, `CW*`, `Mira`, `M`, `MIRA`, `RVA`), semi-regular and long-period
  (`SR`, `L`, `LPV`), other. A source whose entries carry different definite types is `mixed`.

Writes evidence/yield-survey.json (counts only, and ids with tiers and types; no Gaia values).
Run from the repository root under the memory limit.
"""

from __future__ import annotations

import glob
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import duckdb
import numpy as np

from ultrastronomy import catalogue_store as cs
from ultrastronomy import gaia_dr4
from ultrastronomy.hats_store import ang2pix_nest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REGIONS = json.loads((ROOT / "studies/2026-12-07-gaia-dr4-local-store/regions.json").read_text())["regions"]
REGIONS = REGIONS + json.loads((HERE / "regions-added.json").read_text())["regions"]
MATCH = {"ZTF": 1.5, "ATLAS": 2.0, "ASAS-SN": 5.0, "HATTORI": 1.0}
BLEND = {"ZTF": 3.0, "ATLAS": 6.0, "ASAS-SN": 16.0, "HATTORI": 3.0}
EB = {"EW", "EA", "EB", "CBF", "CBH", "DBF", "DBH"}


def kind(t: str, src: str) -> str:
    t = t.strip()
    if src == "hattori" or t in {"BYDra", "RSCVN", "ROT"}:
        return "rotation"
    if t == "ROT:":
        return "rotation_uncertain"
    if t in EB:
        return "eclipsing"
    if t.startswith(("RR", "CEP", "DCEP", "CW")) or t in {"DSCT", "HADS", "Mira", "M", "MIRA", "RVA"}:
        return "pulsating"
    if t in {"SR", "L", "LPV"}:
        return "semiregular_long"
    return "other"


def fnum(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def region_of(ra, dec):
    s = gaia_dr4._pixel_string_of_index(ang2pix_nest(12, ra % 360.0, dec), 12)
    for r in REGIONS:
        if s.startswith(r):
            return r
    return None


def entries():
    """(catalogue, family, match_family, id, ra, dec, period, type, mag)."""
    def table(cat, t):
        it = cs.iter_rows(cat, t)
        cols = next(it)
        return cols, it

    cols, it = table("J/ApJS/249/18", "table2")
    i = {c: cols.index(c) for c in ("ID", "RAJ2000", "DEJ2000", "Per", "Type", "rmag")}
    for r in it:
        p = fnum(r[i["Per"]])
        if p and 8 <= p <= 100:
            yield ("chen2020", "ZTF", "ZTF", r[i["ID"]].strip(), fnum(r[i["RAJ2000"]]), fnum(r[i["DEJ2000"]]), p, r[i["Type"]].strip(), fnum(r[i["rmag"]]))
    cols, it = table("II/366", "catv2021")
    i = {c: cols.index(c) for c in ("ASASSN-V", "RAJ2000", "DEJ2000", "Per", "Type", "Vmag")}
    for r in it:
        p = fnum(r[i["Per"]])
        if p and 8 <= p <= 100:
            yield ("ii366", "ASAS-SN", "ASAS-SN", r[i["ASASSN-V"]].strip(), fnum(r[i["RAJ2000"]]), fnum(r[i["DEJ2000"]]), p, r[i["Type"]].strip(), fnum(r[i["Vmag"]]))
    cols, it = table("J/MNRAS/519/5271", "table")
    i = {c: cols.index(c) for c in ("ASAS-SN", "RAJ2000", "DEJ2000", "P", "Class", "gmag")}
    for r in it:
        p = fnum(r[i["P"]])
        if p and 8 <= p <= 100:
            yield ("christy2023", "ASAS-SN", "ASAS-SN", r[i["ASAS-SN"]].strip(), fnum(r[i["RAJ2000"]]), fnum(r[i["DEJ2000"]]), p, r[i["Class"]].strip(), fnum(r[i["gmag"]]))
    cols, it = table("J/AJ/156/241", "table4")
    i = {c: cols.index(c) for c in ("ATOID", "RAJ2000", "DEJ2000", "fp-lngfitper", "fp-period", "Class", "ls-o-med")}
    for r in it:
        c = r[i["Class"]].strip()
        if c in {"dubious", "IRR", "STOCH"}:
            continue
        p = fnum(r[i["fp-lngfitper"]])
        if not (p and 8 <= p <= 100):
            p = fnum(r[i["fp-period"]])
        if p and 8 <= p <= 100:
            yield ("heinze2018", "ATLAS", "ATLAS", r[i["ATOID"]].strip(), fnum(r[i["RAJ2000"]]), fnum(r[i["DEJ2000"]]), p, c, fnum(r[i["ls-o-med"]]))
    cols, it = table("J/AJ/170/15", "table1")
    i = {c: cols.index(c) for c in ("TIC", "RA_ICRS", "DE_ICRS", "Prot-ZTF-r", "Prot-TESS", "Gmag")}
    for r in it:
        for col, fam in (("Prot-ZTF-r", "ZTF"), ("Prot-TESS", "TESS")):
            p = fnum(r[i[col]])
            if p and 8 <= p <= 100:
                yield ("hattori2025", fam, "HATTORI", "TIC" + r[i["TIC"]].strip(), fnum(r[i["RA_ICRS"]]), fnum(r[i["DE_ICRS"]]), p, "ROT", fnum(r[i["Gmag"]]))


def excluded_ids():
    design = set(json.loads((ROOT / "studies/2026-12-07-gaia-dr4-alias-judgement/evidence/design-diag-probe.json").read_text())["design_ids"])
    objs = json.loads((ROOT / "studies/2026-12-07-gaia-dr4-candidate-reevaluation/evidence/objects.json").read_text())
    near = set()
    for o in objs:
        for g in (o.get("gaia_catalogue") or {}):
            near.add(int(g))
    return design, near


def main() -> None:
    counts = Counter()
    by_region = defaultdict(list)
    for e in entries():
        counts[("entries_8_100", e[0])] += 1
        if e[4] is None or e[5] is None:
            continue
        reg = region_of(e[4], e[5])
        if reg:
            counts[("in_regions", e[0])] += 1
            by_region[reg].append(e)
    con = duckdb.connect()
    con.execute("SET threads=4; SET memory_limit='4GB'")
    root = gaia_dr4.default_root()
    matched = []  # (entry, gaia source_id)
    for reg, es in sorted(by_region.items()):
        files = sorted(glob.glob(str(root / "GaiaSource" / "data" / f"region={reg}" / "*" / "*.parquet")))
        decs = [e[5] for e in es]
        lo, hi = min(decs) - 0.01, max(decs) + 0.01
        a = con.execute(
            "SELECT source_id, ra, dec, pmra, pmdec, ref_epoch, phot_g_mean_mag FROM read_parquet(?) "
            "WHERE dec BETWEEN ? AND ? AND phot_g_mean_mag IS NOT NULL ORDER BY dec", [files, lo, hi]).fetchnumpy()
        sid, ra, dec = a["source_id"], a["ra"], a["dec"]
        pmra = np.nan_to_num(np.asarray(a["pmra"], float))
        pmde = np.nan_to_num(np.asarray(a["pmdec"], float))
        ep = np.nan_to_num(np.asarray(a["ref_epoch"], float), nan=2017.5)
        g = np.asarray(a["phot_g_mean_mag"], float)
        dt = 2016.0 - ep
        cosd = np.cos(np.radians(dec))
        ra16 = ra + pmra * dt / 3.6e6 / np.maximum(cosd, 1e-6)
        de16 = dec + pmde * dt / 3.6e6
        pmtot = np.hypot(pmra, pmde) / 1000.0  # arcsec/yr
        for e in es:
            fam = e[2]
            rb = BLEND[fam] + 3 * 5.0
            j0, j1 = np.searchsorted(dec, [e[5] - rb / 3600, e[5] + rb / 3600])
            if j1 <= j0:
                counts[("no_counterpart", e[0])] += 1
                continue
            sl = slice(j0, j1)
            d = np.hypot((ra16[sl] - e[4]) * math.cos(math.radians(e[5])), de16[sl] - e[5]) * 3600
            tol = MATCH[fam] + 3 * pmtot[sl]
            inm = np.nonzero(d <= tol)[0]
            if not len(inm):
                counts[("no_counterpart", e[0])] += 1
                continue
            k = inm[np.argmin(g[sl][inm])]
            gk = g[sl][k]
            if fam in ("ASAS-SN", "ATLAS") and e[8] is not None and abs(e[8] - gk) > 3.0:
                counts[("magnitude_mismatch", e[0])] += 1
                continue
            blend = np.nonzero((d <= BLEND[fam]) & (g[sl] < gk + 1.0))[0]
            if len(blend) > 1:
                counts[("blended", e[0])] += 1
                continue
            matched.append((e, int(sid[sl][k])))
            counts[("matched", e[0])] += 1
    design, near = excluded_ids()
    keep = [(e, s) for e, s in matched if s not in design and s not in near]
    counts[("excluded_design_or_candidate", "all")] = len(matched) - len(keep)
    # Gaia usable: >= 50 G epochs (counted only).
    ids = sorted({s for _, s in keep})
    nep = {}
    for chunk in range(0, len(ids), 20000):
        part = ids[chunk:chunk + 20000]
        for r in gaia_dr4.query_by_source_ids(gaia_dr4.EPOCH, part, columns=["g_obs_time", "g_flux", "g_n_obs"]):
            ok = (r["g_obs_time"] is not None and math.isfinite(r["g_obs_time"]) and r["g_flux"] is not None
                  and r["g_flux"] > 0 and (r["g_n_obs"] or 0) > 0)
            nep[r["source_id"]] = nep.get(r["source_id"], 0) + ok
    per_src = defaultdict(list)
    for e, s in keep:
        if nep.get(s, 0) >= 50:
            per_src[s].append(e)
        else:
            counts[("gaia_fewer_than_50", e[0])] += 1
    controls = []
    for s, es in per_src.items():
        fams = defaultdict(list)
        for e in es:
            fams[e[1]].append(e)
        transcribed = any(abs(x[6] / y[6] - 1) < 1e-6 for x in es for y in es if x[0] != y[0])
        eb = any(e[7] in EB for e in es)

        def agree(p, q):
            r = p / q
            return abs(r - 1) <= 0.02 or (eb and (abs(r / 2 - 1) <= 0.02 or abs(r * 2 - 1) <= 0.02))

        ok_all = all(agree(x[6], y[6]) for x in es for y in es)
        kinds = {kind(e[7], e[0]) for e in es}
        definite = kinds - {"other", "rotation_uncertain"}
        typ = (definite.pop() if len(definite) == 1 else ("mixed" if definite else (kinds.pop() if len(kinds) == 1 else "other")))
        if not ok_all:
            tier = "conflict"
        elif len(fams) >= 2 and not transcribed:
            tier = "A"
        elif set(fams) == {"ATLAS"}:
            tier = "atlas_only"
        else:
            tier = "B"
        p_ctrl = sorted(e[6] for e in es)[len(es) // 2]
        controls.append({"gaia_dr4_source_id": s, "tier": tier, "type": typ, "families": sorted(fams),
                         "catalogues": sorted({e[0] for e in es}), "catalogue_ids": sorted({e[3] for e in es}),
                         "p_ref_d": round(p_ctrl, 6), "periods_d": sorted(round(e[6], 6) for e in es),
                         "possible_transcription": transcribed, "n_g_epochs": nep[s]})
    ok = [c for c in controls if c["tier"] in ("A", "B")]
    summary = {
        "definition": __doc__,
        "counts": {f"{k[0]}:{k[1]}": v for k, v in sorted(counts.items())},
        "n_controls": len(ok), "n_conflict": sum(c["tier"] == "conflict" for c in controls),
        "n_atlas_only_left_out": sum(c["tier"] == "atlas_only" for c in controls),
        "by_tier": dict(Counter(c["tier"] for c in ok)),
        "by_type": dict(Counter(c["type"] for c in ok)),
        "by_tier_type": {f"{t}:{k}": v for (t, k), v in sorted(Counter((c["tier"], c["type"]) for c in ok).items())},
        "by_period_band": dict(Counter(("8-15" if c["p_ref_d"] < 15 else "15-25.7" if c["p_ref_d"] < 25.7 else
                                         "25.7-34.6" if c["p_ref_d"] < 34.6 else "34.6-60" if c["p_ref_d"] < 60 else "60-100")
                                        for c in ok)),
        "possible_transcriptions": sum(c["possible_transcription"] for c in controls),
    }
    (HERE / "evidence").mkdir(exist_ok=True)
    (HERE / "evidence/yield-survey.json").write_text(json.dumps(summary, indent=1) + "\n")
    with open(HERE / "evidence/yield-controls.jsonl", "w") as f:
        for c in sorted(controls, key=lambda c: c["gaia_dr4_source_id"]):
            f.write(json.dumps(c) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "definition"}, indent=1))


if __name__ == "__main__":
    main()
