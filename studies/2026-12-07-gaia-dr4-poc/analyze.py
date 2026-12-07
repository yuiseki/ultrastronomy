#!/usr/bin/env python3
"""The fixed analysis of plan.md on the DR4 epoch photometry retrieved by retrieve.py.

For each mapped DR4 source and each band (G, BP, RP) separately: rows with finite time and
finite positive flux (G also g_n_obs > 0); time = <band>_obs_time + 2455197.5 (BJD TCB);
magnitude -2.5 log10(flux), median subtracted; flux errors unused; the frozen
`ultrastronomy.periods2.best_period`, unchanged; match / harmonic / no match against the ZTF
reference period at 2 %; the periods2 power at the grid frequency closest to 1/P_ref and its
rank among the grid's peaks; scanning-law flags (precession comb, 6 h spin); the DR4
spurious_signal values against the documented thresholds.

Reads the Parquet rows from data_dir()/gaia-dr4/epoch_photometry/ and stage A from evidence/;
writes evidence/analysis.json. Credit: ESA/Gaia/DPAC.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import duckdb
import numpy as np

from ultrastronomy import data_paths, periods, periods2

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
JD_OFFSET = 2455197.5
MATCH_TOL = 0.02
COMB_TOL = 0.002
SPIN_TOL = 0.01
F_PREC = 5.8
YEAR = 365.25
SIG24_FAINT = 7.206          # median G > 15
SIG24_BRIGHT_HI, SIG24_BRIGHT_LO, SIG35_BRIGHT = 7.984, 5.469, 3.715  # median G <= 15

OBJECTS = {
    4408556953212027520: ("HQ-001", 0.634616),
    4408609661049194368: ("HQ-002", 0.663738),
    4408522284236062592: ("HQ-003", 6.180168),
    4409349323138564352: ("HQ-004", 0.421176),
    2828937044813337216: ("HQ-005", 1.623919),
    4281707018268524928: ("p146 target", 0.312283),
    4281707018265731072: ("p146 neighbour (comparison)", 0.312283),
}
BANDS = {"G": ("g_obs_time", "g_flux"), "BP": ("bp_obs_time", "bp_flux"), "RP": ("rp_obs_time", "rp_flux")}


def comb_frequencies() -> list[tuple[int, int, float]]:
    out = []
    for m in range(-6, 7):
        for n in range(-10, 11):
            f = (m * F_PREC + n) / YEAR
            if f > 0:
                out.append((m, n, f))
    return out


COMB = comb_frequencies()


def scan_flags(f: float) -> dict:
    near = [(m, n, fc) for m, n, fc in COMB if abs(f - fc) <= COMB_TOL]
    spin = [k for k in (1, 2) if abs(f - 4.0 * k) <= SPIN_TOL]
    nearest = min(COMB, key=lambda c: abs(f - c[2]))
    return {
        "near_precession_comb": bool(near),
        "comb_matches": [{"m": m, "n": n, "f_comb": round(fc, 6), "df": round(f - fc, 6)} for m, n, fc in near],
        "nearest_comb": {"m": nearest[0], "n": nearest[1], "f_comb": round(nearest[2], 6), "df": round(f - nearest[2], 6)},
        "near_spin_harmonic_k": spin,
        "flagged": bool(near or spin),
    }


def match_class(p: float, pref: float) -> str:
    if abs(p / pref - 1) <= MATCH_TOL:
        return "match"
    if abs(p / (pref / 2) - 1) <= MATCH_TOL or abs(p / (2 * pref) - 1) <= MATCH_TOL:
        return "harmonic"
    return "no match"


def analyse_band(con, rel: str, cols: set[str], band: str, pref: float) -> dict:
    tcol, fcol = BANDS[band]
    if tcol not in cols or fcol not in cols:
        return {"evaluable": False, "reason": f"columns {tcol}/{fcol} not in the rows"}
    extra = ", g_n_obs" if band == "G" else ""
    gmag = ", g_mag" if band == "G" and "g_mag" in cols else ""
    rows = con.execute(f"SELECT {tcol}, {fcol}{extra}{gmag} FROM {rel}").fetchall()
    n_in = len(rows)
    t, flux, gm = [], [], []
    for r in rows:
        tt, ff = r[0], r[1]
        if tt is None or ff is None:
            continue
        tt, ff = float(tt), float(ff)
        if not (math.isfinite(tt) and math.isfinite(ff) and ff > 0):
            continue
        if band == "G" and not (r[2] is not None and int(r[2]) > 0):
            continue
        t.append(tt + JD_OFFSET)
        flux.append(ff)
        if gmag:
            gm.append(r[3])
    t = np.array(t)
    mag = -2.5 * np.log10(np.array(flux)) if flux else np.array([])
    if len(mag):
        mag = mag - np.median(mag)
    out = {"n_in": n_in, "n_kept": int(len(t)), "n_out": int(n_in - len(t))}
    if len(t):
        out["time_span_d"] = round(float(np.ptp(t)), 4)
        out["bjd_tcb_first_last"] = [round(float(t.min()), 5), round(float(t.max()), 5)]
        out["rms_mag"] = round(float(np.std(mag)), 5)
    if gmag:
        g = [float(x) for x in gm if x is not None and math.isfinite(float(x))]
        out["median_g_mag_of_kept_rows"] = round(float(np.median(g)), 4) if g else None
    res = periods2.best_period(t, mag) if len(t) else None
    if len(t) < periods.MIN_POINTS or res is None:
        out.update(evaluable=False, reason=f"fewer than {periods.MIN_POINTS} rows or zero span/variance")
        return out
    out["evaluable"] = True
    out["best_period_d"] = res["period"]
    out["periods2_log10_fap_not_interpreted"] = res["log10_fap"]
    out["n_points"] = res["n_points"]
    f_best = 1.0 / res["period"]
    out["best_frequency_per_d"] = round(f_best, 6)
    out["match_class"] = match_class(res["period"], pref)
    out["ratio_to_p_ref"] = round(res["period"] / pref, 5)
    # power at the grid frequency closest to 1/P_ref, on the same grid and periodogram periods2 uses
    span = float(np.ptp(t))
    freqs = periods2.frequency_grid(span)
    power = periods.lomb_scargle(t, mag, freqs)
    i_best = int(np.argmax(power))
    out["grid_check_best_period_d"] = round(float(1 / freqs[i_best]), 6)
    f_ref = 1.0 / pref
    j = int(np.argmin(np.abs(freqs - f_ref)))
    peaks = np.flatnonzero((power[1:-1] > power[:-2]) & (power[1:-1] >= power[2:])) + 1
    p_ref = float(power[j])
    out["at_1_over_p_ref"] = {
        "f_ref": round(f_ref, 6),
        "nearest_grid_f": round(float(freqs[j]), 6),
        "grid_step": round(float(1.0 / (periods.OVERSAMPLE * span)), 7),
        "power": round(p_ref, 4),
        "best_power": round(float(power[i_best]), 4),
        "is_local_peak": bool(j in set(peaks.tolist())),
        "rank_among_peaks": int(1 + np.sum(power[peaks] > p_ref)),
        "n_peaks": int(len(peaks)),
        "f_ref_masked_by_periods2": bool(periods2.masked(np.array([f_ref]))[0]),
    }
    out["scanning_law"] = scan_flags(f_best)
    return out


def spurious_assessment(ss: dict | None, median_g: float | None, pref: float) -> dict | None:
    if not ss:
        return None

    def num(k):
        v = ss.get(k)
        try:
            v = float(v)
        except (TypeError, ValueError):
            return None
        return v if math.isfinite(v) else None

    sig24, sig35 = num("phot_g_scanangle_sig24"), num("astro_scanangle_sig35")
    out = {k: ss.get(k) for k in ss if k != "source_id"}
    if num("phot_g_freq"):
        out["phot_g_period_d"] = round(1 / num("phot_g_freq"), 6)
        out["phot_g_freq_scanning_law"] = scan_flags(num("phot_g_freq"))
        out["phot_g_period_match_class_vs_p_ref"] = match_class(1 / num("phot_g_freq"), pref)
        out["phot_g_period_ratio_to_p_ref"] = round((1 / num("phot_g_freq")) / pref, 5)
    out["median_g_used_for_threshold"] = median_g
    if sig24 is not None and sig24 <= min(SIG24_FAINT, SIG24_BRIGHT_LO):
        # below both rules whatever the median G is
        out["threshold_rule"] = f"sig24 <= {SIG24_BRIGHT_LO}: below the G<=15 and the G>15 rule alike"
        out["exceeds_threshold"] = False
    elif sig24 is None or median_g is None:
        out["threshold_verdict"] = "not evaluable (missing sig24 or median G)"
    elif median_g > 15:
        out["threshold_rule"] = f"median G > 15: spurious if phot_g_scanangle_sig24 > {SIG24_FAINT}"
        out["exceeds_threshold"] = sig24 > SIG24_FAINT
    else:
        out["threshold_rule"] = (f"median G <= 15: spurious if sig24 > {SIG24_BRIGHT_HI}, or "
                                 f"{SIG24_BRIGHT_LO} < sig24 <= {SIG24_BRIGHT_HI} and astro_scanangle_sig35 > {SIG35_BRIGHT}")
        out["exceeds_threshold"] = sig24 > SIG24_BRIGHT_HI or (
            SIG24_BRIGHT_LO < sig24 <= SIG24_BRIGHT_HI and sig35 is not None and sig35 > SIG35_BRIGHT)
    n_obs = num("phot_g_n_obs")
    out["threshold_table_condition_ge_40_g_fov_transits"] = None if n_obs is None else n_obs >= 40
    return out


def main() -> None:
    a = json.loads((EVIDENCE / "stage_a_catalogue.json").read_text())
    store = data_paths.data_dir() / "gaia-dr4" / "epoch_photometry"
    ss_rows = {int(r["source_id"]): r for r in a["queries"].get("q6_spurious_signal", {}).get("rows", [])}
    con = duckdb.connect()
    results = []
    for dr3, (label, pref) in OBJECTS.items():
        dr4s = a["mapping"][str(dr3)]["probable_dr4_ids"]
        if not dr4s:
            results.append({"dr3": dr3, "label": label, "status": "unmapped: no probable_match row"})
            continue
        for dr4 in dr4s:
            entry = {"dr3": dr3, "dr4": dr4, "label": label, "p_ref_d": pref}
            files = {r: sorted(store.glob(f"region=*/source_id={dr4}_{r}.parquet")) for r in ("route1", "route2")}
            route = "route1" if files["route1"] else ("route2" if files["route2"] else None)
            if route is None:
                entry["status"] = "no epoch rows retrieved (not retrieved, not a null)"
                entry["spurious_signal"] = spurious_assessment(ss_rows.get(dr4), None, pref)
                results.append(entry)
                continue
            path = files[route][0]
            entry["rows_from"] = route
            entry["rows_file"] = str(path.relative_to(data_paths.data_dir()))
            rel = f"read_parquet('{path.as_posix()}')"
            cols = {r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {rel}").fetchall()}
            entry["bands"] = {b: analyse_band(con, rel, cols, b, pref) for b in BANDS}
            if files["route1"] and files["route2"]:
                n1 = con.execute(f"SELECT count(*) FROM read_parquet('{files['route1'][0].as_posix()}')").fetchone()[0]
                n2 = con.execute(f"SELECT count(*) FROM read_parquet('{files['route2'][0].as_posix()}')").fetchone()[0]
                entry["route1_vs_route2_row_count"] = [int(n1), int(n2)]
            mg = entry["bands"]["G"].get("median_g_mag_of_kept_rows")
            entry["spurious_signal"] = spurious_assessment(ss_rows.get(dr4), mg, pref)
            results.append(entry)
    # p146 target and neighbour, on equal terms
    p146 = {}
    for e in results:
        if e["label"].startswith("p146") and "bands" in e:
            p146[e["label"]] = {b: v.get("match_class") for b, v in e["bands"].items()}
    out = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
           "method": {"search": "ultrastronomy.periods2.best_period, unchanged", "match_tolerance": MATCH_TOL,
                      "comb": "f=(m*5.8+n)/365.25, |m|<=6, |n|<=10, f>0, within 0.002 d^-1",
                      "spin": "within 0.01 d^-1 of 4 or 8 d^-1", "flux_errors": "not used",
                      "fap": "periods2 log10 FAP reported, not interpreted (not calibrated for Gaia sampling)"},
           "results": results, "p146_target_vs_neighbour": p146}
    (EVIDENCE / "analysis.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for e in results:
        if "bands" not in e:
            print(e["dr3"], e.get("dr4"), e["label"], e["status"])
            continue
        for b, v in e["bands"].items():
            print(e["dr3"], e["dr4"], e["label"], b, v.get("n_kept"), v.get("best_period_d"), v.get("match_class"),
                  (v.get("at_1_over_p_ref") or {}).get("rank_among_peaks"), (v.get("scanning_law") or {}).get("flagged"))


if __name__ == "__main__":
    main()
