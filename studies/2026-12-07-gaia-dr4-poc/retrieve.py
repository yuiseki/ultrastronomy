#!/usr/bin/env python3
"""Stage A (ESA Gaia TAP catalogue rows) and stage B (DR4 epoch photometry) of plan.md.

Usage, one stage per call, in order:

    python retrieve.py stage-a     # metadata of the queried tables, then at most six ADQL queries
    python retrieve.py stage-b1    # route 1: one DataLink GET (one retry after 10 min on failure)
    python retrieve.py stage-b2    # route 2: official Parquet over HTTP with DuckDB httpfs

Raw responses go under data_dir()/gaia-dr4/2026-12-07-gaia-dr4-poc/, retrieved epoch rows as
Parquet under data_dir()/gaia-dr4/epoch_photometry/region=<R>/. Nothing raw is written into the
study directory; evidence/ gets request records (URL, parameters, UTC time, status, bytes,
SHA-256), the derived catalogue values, counts and feasibility measurements.

A stage that already completed is not sent again: each request is recorded in
evidence/requests.json, and a stage refuses to run twice.

Credit: ESA/Gaia/DPAC.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from ultrastronomy import data_paths

STUDY = "2026-12-07-gaia-dr4-poc"
HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
RAW = data_paths.data_dir() / "gaia-dr4" / STUDY
STORE = data_paths.data_dir() / "gaia-dr4" / "epoch_photometry"

ESA_TAP = "https://gea.esac.esa.int/tap-server/tap"
ARI_TAP = "https://gaia.ari.uni-heidelberg.de/tap"
DATALINK = "https://gea.esac.esa.int/data-server/data"
CDN_EP = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry"
USER_AGENT = "ultrastronomy-research/1.0"

RETRY_WAIT_S = 600
TAP_TIMEOUT_S = 120
DATALINK_TIMEOUT_S = 600
DATALINK_CAP = 50 * 1000 * 1000
ROUTE2_CAP = 500 * 1000 * 1000
TAP_CAP = 20 * 1000 * 1000
FOOTER_GUARD = 20 * 1000 * 1000

# Fixed objects of the plan: Gaia DR3 id, label, reference period (d).
OBJECTS = [
    (4408556953212027520, "HQ-001", 0.634616),
    (4408609661049194368, "HQ-002", 0.663738),
    (4408522284236062592, "HQ-003", 6.180168),
    (4409349323138564352, "HQ-004", 0.421176),
    (2828937044813337216, "HQ-005", 1.623919),
    (4281707018268524928, "p146 target", 0.312283),
    (4281707018265731072, "p146 neighbour (comparison)", 0.312283),
]
DR3_IDS = [o[0] for o in OBJECTS]
HQ003_DR3 = 4408522284236062592

TABLES = [
    "gaiadr4.dr3_neighbourhood", "gaiadr4.all_source_flags", "gaiadr4.vari_classifier_result",
    "gaiadr4.vari_summary", "gaiadr4.spurious_signal", "gaiadr4.vari_eclipsing_binary",
    "gaiadr4.vari_rotation_modulation", "gaiadr4.vari_rrlyrae", "gaiadr4.vari_cepheid",
    "gaiadr4.vari_long_period_variable", "gaiadr4.vari_short_timescale",
]
# in_vari_* flag -> (class table, its period column as named in the plan)
PERIOD_COLUMNS = {
    "in_vari_eclipsing_binary": ("vari_eclipsing_binary", "frequency"),
    "in_vari_rotation_modulation": ("vari_rotation_modulation", "best_rotation_period"),
    "in_vari_rrlyrae": ("vari_rrlyrae", "pf"),
    "in_vari_cepheid": ("vari_cepheid", "pf"),
    "in_vari_long_period_variable": ("vari_long_period_variable", "model_phot_frequency"),
    "in_vari_short_timescale": ("vari_short_timescale", "frequency"),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def load_json(path: Path, default):
    return json.loads(path.read_text()) if path.exists() else default


def save_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(path)


def partial(out_path: Path) -> Path:
    """In-progress copy of an evidence file: a checkpoint, so it lives under tmp/studies/."""
    return data_paths.study_untracked_file(HERE, out_path.stem + ".partial.json")


def record_request(rec: dict) -> None:
    path = EVIDENCE / "requests.json"
    log = load_json(path, [])
    log.append(rec)
    save_json(path, log)


def rel_data(path: Path) -> str:
    """A data path written relative to data_dir(), so no machine path enters the evidence."""
    return str(path.resolve().relative_to(data_paths.data_dir().resolve()))


def http(label: str, method: str, url: str, params: dict | None, cap: int, timeout: float,
         raw_name: str, extra: dict | None = None) -> tuple[dict, bytes | None]:
    """One request. Saves the body under RAW and records it; never raises on network errors."""
    data = None
    full_url = url
    if method == "GET" and params:
        full_url = url + "?" + urllib.parse.urlencode(params)
    elif method == "POST":
        data = urllib.parse.urlencode(params or {}).encode()
    rec = {"label": label, "method": method, "url": url, "params": params,
           "requested_at_utc": utc_now(), **(extra or {})}
    body = None
    t0 = time.monotonic()
    try:
        req = urllib.request.Request(full_url, data=data, method=method,
                                     headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            rec["http_status"] = resp.status
            rec["content_type"] = resp.headers.get("Content-Type")
            rec["content_disposition"] = resp.headers.get("Content-Disposition")
            body = resp.read(cap + 1)
    except urllib.error.HTTPError as exc:
        rec["http_status"] = exc.code
        rec["content_type"] = exc.headers.get("Content-Type") if exc.headers else None
        try:
            body = exc.read(cap + 1)
        except Exception:  # noqa: BLE001 - recorded, not hidden
            body = None
        rec["error"] = f"HTTPError: {exc.code} {exc.reason}"
    except Exception as exc:  # noqa: BLE001 - every failure is recorded as such
        rec["http_status"] = None
        rec["error"] = f"{type(exc).__name__}: {exc}"
    rec["elapsed_s"] = round(time.monotonic() - t0, 3)
    rec["completed_at_utc"] = utc_now()
    if body is not None:
        rec["over_cap"] = len(body) > cap
        rec["bytes"] = len(body)
        rec["sha256"] = hashlib.sha256(body).hexdigest()
        RAW.mkdir(parents=True, exist_ok=True)
        out = RAW / raw_name
        out.write_bytes(body)
        rec["raw_file"] = rel_data(out)
    else:
        rec["bytes"] = 0
        rec["sha256"] = None
    record_request(rec)
    return rec, body


# ---------------------------------------------------------------- stage A

def tap_error(body: bytes | None) -> str | None:
    """The TAP error message of a VOTable error document, if the body is one."""
    if not body or not body.lstrip().startswith(b"<"):
        return None
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return "unparseable XML body"
    for el in root.iter():
        if el.tag.endswith("INFO") and el.get("name") == "QUERY_STATUS" and el.get("value") == "ERROR":
            return (el.text or "").strip() or "QUERY_STATUS=ERROR"
    return None


def tap_query(label: str, adql: str, start: int = 0) -> dict:
    """ESA sync query; on service failure one retry after 10 min, then once at ARI.

    A TAP error document with HTTP 200 or 400 (the query itself refused, e.g. an unknown
    column) is not a service failure and is not retried. An error document with HTTP 408 or
    5xx (job timeout, overload) is a service failure. `start` skips attempts already made.
    """
    params = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}
    attempts = [("ESA", ESA_TAP, 0), ("ESA retry", ESA_TAP, RETRY_WAIT_S), ("ARI fallback", ARI_TAP, 0)]
    out = {"label": label, "adql": adql, "attempts": []}
    for k, (who, base, wait) in enumerate(attempts):
        if k < start:
            continue
        if wait and k > start:
            time.sleep(wait)
        rec, body = http(label, "POST", base + "/sync", params, TAP_CAP, TAP_TIMEOUT_S,
                         f"stageA_{label}_{k}.csv", {"service": who})
        out["attempts"].append({k2: rec.get(k2) for k2 in ("service", "requested_at_utc", "http_status", "bytes", "sha256", "error")})
        err = tap_error(body)
        if rec.get("http_status") == 200 and err is None and body is not None and not rec["over_cap"]:
            rows = list(csv.DictReader(io.StringIO(body.decode("utf-8"))))
            out.update(status="ok", service=who, rows=rows)
            return out
        if err is not None and rec.get("http_status") in (200, 400):
            out.update(status="query_refused", service=who, tap_error=err)
            return out
    out["status"] = "not_retrieved"
    return out


def table_columns() -> tuple[dict, dict]:
    """Column names of the queried tables from the ESA TAP /tables metadata (no rows)."""
    params = {"tables": ",".join(TABLES)}
    rec, body = http("tap_tables_metadata", "GET", ESA_TAP + "/tables", params, TAP_CAP,
                     TAP_TIMEOUT_S, "tap_tables_metadata.xml")
    cols: dict[str, list[str]] = {}
    if rec.get("http_status") == 200 and body:
        root = ET.fromstring(body)
        for tab in root.iter():
            if not tab.tag.endswith("table"):
                continue
            name = next((c.text for c in tab if c.tag.endswith("name")), None)
            if not name:
                continue
            cols[name.strip()] = [
                next(cc.text for cc in col if cc.tag.endswith("name")).strip()
                for col in tab if col.tag.endswith("column")]
    return rec, cols


def ids_sql(ids) -> str:
    return ", ".join(str(int(i)) for i in ids)


def truthy(v: str | None) -> bool:
    return str(v).strip().lower() in ("true", "t", "1")


def stage_a() -> None:
    out_path = EVIDENCE / "stage_a_catalogue.json"
    if out_path.exists():
        sys.exit(f"{out_path.name} exists: stage A already ran; not sending its queries again")
    result: dict = {"credit": "ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b)",
                    "service": "ESA Gaia Archive TAP, anonymous", "queries": {}, "deviations": []}
    meta_rec, cols = table_columns()
    result["metadata_request"] = {k: meta_rec.get(k) for k in ("url", "params", "requested_at_utc", "http_status", "bytes", "sha256", "error")}
    result["tables_in_metadata"] = sorted(cols)
    if not cols:
        save_json(partial(out_path), result)
        sys.exit("TAP /tables metadata gave no columns; no query sent (see evidence/requests.json)")
    save_json(partial(out_path), result)

    def check(table: str, wanted: list[str]) -> list[str]:
        have = cols.get(f"gaiadr4.{table}")
        if have is None:
            return [f"table gaiadr4.{table} not in TAP metadata"]
        return [c for c in wanted if c not in have]

    def run(key: str, table: str, wanted: list[str], adql: str) -> dict | None:
        missing = check(table, wanted)
        if missing:
            result["queries"][key] = {"status": "not_run", "reason": f"columns not in TAP metadata: {missing}", "adql": adql}
            result["deviations"].append(f"{key}: not run, missing {missing}")
            return None
        q = tap_query(key, adql)
        result["queries"][key] = q
        save_json(partial(out_path), result)
        return q if q["status"] == "ok" else None

    # 1. DR3 -> DR4 neighbourhood
    c1 = ["source_id", "dr3_source_id", "angular_distance", "magnitude_difference", "probable_match"]
    q1 = run("q1_dr3_neighbourhood", "dr3_neighbourhood", c1,
             f"SELECT {', '.join(c1)} FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({ids_sql(DR3_IDS)})")
    mapping = {}
    for dr3 in DR3_IDS:
        rows = [r for r in (q1["rows"] if q1 else []) if int(r["dr3_source_id"]) == dr3]
        mapping[str(dr3)] = {
            "neighbourhood_rows": rows,
            "probable_dr4_ids": [int(r["source_id"]) for r in rows if truthy(r["probable_match"])],
        }
    result["mapping"] = mapping
    dr4_ids = sorted({i for m in mapping.values() for i in m["probable_dr4_ids"]})
    result["probable_dr4_ids"] = dr4_ids
    if not dr4_ids:
        result["deviations"].append("no probable DR4 match returned: queries 2 to 6 not run")
        save_json(out_path, result)
        partial(out_path).unlink(missing_ok=True)
        return

    c2 = ["source_id", "has_epoch_photometry", "phot_variable_flag", "phot_variable_score", "phot_variable_best_class"]
    run("q2_all_source_flags", "all_source_flags", c2,
        f"SELECT {', '.join(c2)} FROM gaiadr4.all_source_flags WHERE source_id IN ({ids_sql(dr4_ids)})")

    c3 = ["source_id", "classifier_name", "classifier_best_class_name", "classifier_best_class_prob"]
    run("q3_vari_classifier_result", "vari_classifier_result", c3,
        f"SELECT {', '.join(c3)} FROM gaiadr4.vari_classifier_result "
        f"WHERE classifier_name = 'Ovr' AND source_id IN ({ids_sql(dr4_ids)})")

    vs = cols.get("gaiadr4.vari_summary", [])
    c4_stats = [c for c in vs if re.fullmatch(r"(num_selected|time_duration)_(g_fov|bp|rp)", c)]
    c4_flags = [c for c in vs if c.startswith("in_vari_")]
    result["vari_summary_columns_chosen"] = {"stats": c4_stats, "in_vari_flags": c4_flags}
    if len(c4_stats) != 6:
        result["deviations"].append(f"q4: expected 6 num_selected/time_duration columns for g_fov, bp, rp; metadata gives {c4_stats}")
    c4 = ["source_id"] + c4_stats + c4_flags
    q4 = run("q4_vari_summary", "vari_summary", c4,
             f"SELECT {', '.join(c4)} FROM gaiadr4.vari_summary WHERE source_id IN ({ids_sql(dr4_ids)})")

    c6 = ["source_id", "phot_g_freq", "phot_g_freq_fap", "phot_g_scanangle_sig24", "astro_scanangle_sig35",
          "phot_g_corr_ipd", "phot_g_corr_exf", "phot_g_n_obs"]
    run("q6_spurious_signal", "spurious_signal", c6,
        f"SELECT {', '.join(c6)} FROM gaiadr4.spurious_signal WHERE source_id IN ({ids_sql(dr4_ids)})")

    run_q5(result, q4, c4_flags, check)
    result["n_queries_sent"] = sum(1 for q in result["queries"].values() if "attempts" in q)
    save_json(out_path, result)
    partial(out_path).unlink(missing_ok=True)


def run_q5(result: dict, q4: dict | None, c4_flags: list[str], check) -> None:
    """5. period column of every class table a source is flagged in (one query, left joins)."""
    if q4:
        flagged: dict[str, list[int]] = {}
        for r in q4["rows"]:
            for flag in c4_flags:
                if truthy(r.get(flag)):
                    flagged.setdefault(flag, []).append(int(r["source_id"]))
        result["in_vari_flagged"] = flagged
        with_period = {f: v for f, v in flagged.items() if f in PERIOD_COLUMNS}
        not_listed = sorted(set(flagged) - set(PERIOD_COLUMNS) - {"in_vari_classifier_result"})
        if not_listed:
            result["flagged_in_tables_without_plan_period_column"] = not_listed
        if with_period:
            ids5 = sorted({i for v in with_period.values() for i in v})
            sel, joins, missing = ["s.source_id"], [], []
            for k, flag in enumerate(sorted(with_period)):
                table, col = PERIOD_COLUMNS[flag]
                miss = check(table, ["source_id", col])
                if miss:
                    missing.append((table, miss))
                    continue
                sel.append(f"t{k}.{col} AS {table}__{col}")
                joins.append(f"LEFT OUTER JOIN gaiadr4.{table} AS t{k} ON t{k}.source_id = s.source_id")
            if missing:
                result["deviations"].append(f"q5: columns missing {missing}")
            adql = (f"SELECT {', '.join(sel)} FROM gaiadr4.vari_summary AS s {' '.join(joins)} "
                    f"WHERE s.source_id IN ({ids_sql(ids5)})")
            result["queries"]["q5_class_periods"] = tap_query("q5_class_periods", adql)
        else:
            result["queries"]["q5_class_periods"] = {"status": "not_needed", "reason": "no source flagged in any of the six class tables"}
    else:
        result["queries"]["q5_class_periods"] = {"status": "not_run", "reason": "query 4 did not return rows"}


def stage_a_resume() -> None:
    """Send query 4's unused ARI attempt, then query 5, after stage A misread a 408 as a refusal.

    Stage A's first version treated an ESA error document returned with HTTP 408 (job
    timeout) as the query being refused and skipped the plan's ARI attempt. That attempt was
    never made, so it is made here, once; query 5 then gets its own attempts.
    """
    out_path = EVIDENCE / "stage_a_catalogue.json"
    result = load_json(out_path, None)
    q4 = result["queries"]["q4_vari_summary"]
    if any(a["service"] == "ARI fallback" for a in q4.get("attempts", [])):
        sys.exit("query 4 already had its ARI attempt")
    if q4.get("status") != "query_refused" or q4["attempts"][-1]["http_status"] != 408:
        sys.exit("query 4 is not in the state this resume is for")
    meta_raw = RAW / "tap_tables_metadata.xml"
    root = ET.fromstring(meta_raw.read_bytes())
    cols: dict[str, list[str]] = {}
    for tab in root.iter():
        if tab.tag.endswith("table"):
            name = next((c.text for c in tab if c.tag.endswith("name")), None)
            if name:
                cols[name.strip()] = [next(cc.text for cc in col if cc.tag.endswith("name")).strip()
                                      for col in tab if col.tag.endswith("column")]

    def check(table: str, wanted: list[str]) -> list[str]:
        have = cols.get(f"gaiadr4.{table}")
        return [f"table gaiadr4.{table} not in TAP metadata"] if have is None else [c for c in wanted if c not in have]

    earlier = q4["attempts"]
    q = tap_query("q4_vari_summary", q4["adql"], start=2)
    q["attempts"] = earlier + q["attempts"]
    q["note"] = ("attempts 1-2 by stage A; the ARI attempt sent later by stage-a-resume because stage A "
                 "misclassified the ESA HTTP 408 'Job timeout/aborted' as a query refusal")
    result["queries"]["q4_vari_summary"] = q
    result["deviations"].append("q4: ARI fallback attempt sent by stage-a-resume at "
                                + q["attempts"][-1]["requested_at_utc"] + " instead of right after the ESA retry (script bug, fixed)")
    c4_flags = result["vari_summary_columns_chosen"]["in_vari_flags"]
    run_q5(result, q if q["status"] == "ok" else None, c4_flags, check)
    result["n_queries_sent"] = sum(1 for x in result["queries"].values() if "attempts" in x)
    save_json(out_path, result)


# ---------------------------------------------------------------- regions

def region_files(sizes_path: Path) -> dict[str, list[tuple[str, int]]]:
    regions: dict[str, list[tuple[str, int]]] = {}
    for line in sizes_path.read_text().splitlines():
        if not line.strip():
            continue
        path, size = line.split("\t")
        m = re.match(r"\./data/region=([0-9A-Fa-f]+)/(.+\.parquet)$", path)
        if m:
            regions.setdefault(m.group(1), []).append((m.group(2), int(size)))
    return regions


def region_of(source_id: int, regions) -> str | None:
    hp12 = source_id >> 35
    digits = "%X" % (hp12 >> 24) + "".join(str((hp12 >> (2 * (12 - k))) & 3) for k in range(1, 13))
    hits = [r for r in regions if digits.startswith(r.upper())]
    return max(hits, key=len) if hits else None


def get_sizes_file() -> Path:
    path = RAW / "_data_file_sizes.txt"
    if path.exists():
        return path
    rec, body = http("ep_data_file_sizes", "GET", CDN_EP + "/_data_file_sizes.txt", None,
                     50 * 1000 * 1000, 300, "_data_file_sizes.txt")
    if rec.get("http_status") != 200 or body is None:
        sys.exit(f"_data_file_sizes.txt not retrieved: {rec.get('error')}")
    return path


# ---------------------------------------------------------------- stage B, route 1

def targets() -> list[dict]:
    a = load_json(EVIDENCE / "stage_a_catalogue.json", None)
    if a is None:
        sys.exit("stage A has not run")
    flags = {}
    q2 = a["queries"].get("q2_all_source_flags", {})
    for r in q2.get("rows", []):
        flags[int(r["source_id"])] = truthy(r["has_epoch_photometry"])
    out = []
    for dr3, label, pref in OBJECTS:
        for dr4 in a["mapping"][str(dr3)]["probable_dr4_ids"]:
            out.append({"dr3": dr3, "dr4": dr4, "label": label, "has_epoch_photometry": flags.get(dr4)})
    return out


def decode_payload(body: bytes) -> list[tuple[str, bytes]]:
    """(member name, bytes) of a DataLink response: ZIP, gzip or plain."""
    if body[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            members = []
            for n in z.namelist():
                data = z.read(n)
                if data[:2] == b"\x1f\x8b":
                    data = gzip.decompress(data)
                    n = n.removesuffix(".gz")
                members.append((n, data))
            return members
    if body[:2] == b"\x1f\x8b":
        return [("payload", gzip.decompress(body))]
    return [("payload", body)]


def write_rows(con, select_sql: str, source_id: int, region: str, route: str) -> dict:
    out_dir = STORE / f"region={region}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"source_id={source_id}_{route}.parquet"
    con.execute(f"COPY ({select_sql}) TO '{out.as_posix()}' (FORMAT parquet)")
    n = con.execute(f"SELECT count(*) FROM read_parquet('{out.as_posix()}')").fetchone()[0]
    return {"file": rel_data(out), "rows": int(n), "sha256_of_written_parquet": hashlib.sha256(out.read_bytes()).hexdigest()}


def stage_b1() -> None:
    import duckdb

    out_path = EVIDENCE / "stage_b_route1.json"
    if out_path.exists():
        sys.exit(f"{out_path.name} exists: route 1 already ran")
    tg = targets()
    ids = sorted({t["dr4"] for t in tg if t["has_epoch_photometry"]})
    result = {"targets": tg, "requested_ids": ids, "attempts": []}
    if not ids:
        result["status"] = "not_run: no mapped id with has_epoch_photometry"
        save_json(out_path, result)
        return
    params = {"RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "ID": ",".join(str(i) for i in ids),
              "FORMAT": "ECSV", "DATA_STRUCTURE": "DATAMODEL_GAIA"}
    body = None
    for k, wait in enumerate((0, RETRY_WAIT_S)):
        if wait:
            time.sleep(wait)
        rec, body = http("route1_datalink", "GET", DATALINK, params, DATALINK_CAP, DATALINK_TIMEOUT_S,
                         f"route1_datalink_{k}.bin", {"attempt": k})
        result["attempts"].append({x: rec.get(x) for x in ("attempt", "requested_at_utc", "completed_at_utc", "http_status", "content_type", "content_disposition", "bytes", "sha256", "over_cap", "error", "elapsed_s")})
        if rec.get("http_status") == 200 and body and not rec["over_cap"]:
            break
        body = None
    if body is None:
        result["status"] = "not_retrieved"
        save_json(out_path, result)
        return
    sizes = get_sizes_file()
    regions = region_files(sizes)
    members = decode_payload(body)
    result["members"] = [{"name": n, "bytes": len(d), "sha256": hashlib.sha256(d).hexdigest()} for n, d in members]
    work = RAW / "route1_extracted"
    work.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    per_source = {}
    for n, d in members:
        p = work / Path(n).name
        p.write_bytes(d)
        rel = f"read_csv('{p.as_posix()}', comment='#', header=true, sample_size=-1)"
        try:
            cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {rel}").fetchall()]
        except Exception as exc:  # noqa: BLE001
            result.setdefault("parse_errors", []).append({"member": n, "error": str(exc)})
            continue
        result.setdefault("columns", {})[n] = cols
        if "source_id" not in cols:
            result.setdefault("parse_errors", []).append({"member": n, "error": "no source_id column"})
            continue
        for (sid,) in con.execute(f"SELECT DISTINCT source_id FROM {rel}").fetchall():
            sid = int(sid)
            region = region_of(sid, regions)
            per_source[str(sid)] = {"region": region, **write_rows(con, f"SELECT * FROM {rel} WHERE source_id = {sid}", sid, region, "route1")}
    result["per_source"] = per_source
    result["delivered_ids"] = sorted(int(s) for s in per_source)
    result["missing_ids"] = [i for i in ids if str(i) not in per_source]
    result["status"] = "retrieved"
    save_json(out_path, result)


def feasibility() -> None:
    """Offline: Gaia DR4 epoch-photometry regions covering the HATS Norder-5 pixels explored so far.

    Reads studies/exploration-registry.json (the committed registry as it stands) and the
    _data_file_sizes.txt fetched in stage B; sends no request. A region of level <= 5 covers a
    level-5 pixel when its name is a prefix of the pixel's name; a level-6 region lies inside
    one when the pixel's name is a prefix of the region's.
    """
    reg_path = HERE.parent / "exploration-registry.json"
    registry = json.loads(reg_path.read_text())
    regions = region_files(get_sizes_file())
    pixels = sorted({tuple(p["partition"]) for p in registry["patches"]})
    orders = sorted({o for o, _, _ in pixels})
    covering: dict[str, int] = {}
    per_pixel = []
    for order, _dir, npix in pixels:
        name = "%X" % (npix >> (2 * order)) + "".join(str((npix >> (2 * (order - k))) & 3) for k in range(1, order + 1))
        hit = [r for r in regions if name.startswith(r.upper()) or r.upper().startswith(name)]
        for r in hit:
            covering[r] = sum(sz for _, sz in regions[r])
        per_pixel.append({"norder": order, "npix": npix, "name": name, "regions": hit})
    levels: dict[int, int] = {}
    for r in covering:
        levels[len(r) - 1] = levels.get(len(r) - 1, 0) + 1
    out = {
        "registry_updated_at": registry.get("updated_at"),
        "n_patches": len(registry["patches"]),
        "hats_orders": orders,
        "n_distinct_pixels": len(pixels),
        "n_regions_covering": len(covering),
        "regions_by_level": {str(k): v for k, v in sorted(levels.items())},
        "bytes_of_covering_regions": sum(covering.values()),
        "n_files_of_covering_regions": sum(len(regions[r]) for r in covering),
        "all_regions_bytes": sum(sz for fl in regions.values() for _, sz in fl),
        "n_regions_total": len(regions),
        "per_pixel": per_pixel,
    }
    save_json(EVIDENCE / "route2_store_cost_explored_patches.json", out)
    print({k: v for k, v in out.items() if k != "per_pixel"})


# ---------------------------------------------------------------- stage B, route 2

class HttpMeter:
    """Bytes DuckDB's httpfs transferred, from its own HTTP log (Content-Length of each response)."""

    def __init__(self, con):
        self.con = con
        self.seen = 0
        self.total = 0
        self.requests: list[dict] = []

    def update(self) -> int:
        rows = self.con.execute(
            "SELECT request.type, request.url, request.headers['Range'], response.status, "
            "response.headers['Content-Length'] FROM duckdb_logs_parsed('HTTP')").fetchall()
        new = rows[self.seen:]
        self.seen = len(rows)
        for typ, url, rng, status, clen in new:
            b = int(clen) if (typ == "GET" and clen) else 0
            self.total += b
            self.requests.append({"type": typ, "url": url, "range": rng, "status": status, "bytes": b})
        return self.total


def stage_b2() -> None:
    import duckdb

    out_path = EVIDENCE / "stage_b_route2.json"
    if out_path.exists():
        sys.exit(f"{out_path.name} exists: route 2 already ran")
    r1 = load_json(EVIDENCE / "stage_b_route1.json", None)
    if r1 is None:
        sys.exit("route 1 has not run")
    tg = targets()
    delivered = set(r1.get("delivered_ids", []))
    todo = [t for t in tg if t["dr3"] == HQ003_DR3 or t["dr4"] not in delivered]
    sizes = get_sizes_file()
    regions = region_files(sizes)
    result: dict = {"cap_bytes": ROUTE2_CAP, "sources": [], "deviations": [],
                    "sizes_file": {"bytes": sizes.stat().st_size, "sha256": hashlib.sha256(sizes.read_bytes()).hexdigest()}}
    # sizes of the regions of all six objects (feasibility), whether or not route 2 reads them
    result["regions_of_all_targets"] = {}
    for t in tg:
        reg = region_of(t["dr4"], regions)
        files = regions.get(reg, [])
        result["regions_of_all_targets"][str(t["dr4"])] = {
            "dr3": t["dr3"], "label": t["label"], "region": reg, "level": len(reg) - 1 if reg else None,
            "n_files": len(files), "bytes": sum(s for _, s in files)}
    con = duckdb.connect()
    con.execute("SET autoinstall_known_extensions=false")
    con.execute("SET autoload_known_extensions=false")
    con.execute("LOAD httpfs")
    con.execute("SET enable_http_metadata_cache=true")
    con.execute("CALL enable_logging('HTTP')")
    meter = HttpMeter(con)
    # bytes of an earlier route-2 run that stopped on a code error count against the same cap
    prior = load_json(EVIDENCE / "stage_b_route2_run1_error.json", None)
    if prior:
        meter.total = int(prior["bytes_transferred_total"])
        result["bytes_carried_from_run1"] = meter.total
        result["deviations"].append("run 1 of route 2 stopped on a code error (length(BLOB) in the kv-metadata query) "
                                    f"after {meter.total} bytes; its record is stage_b_route2_run1_error.json, and its bytes count against the cap")
    schema_done = False
    stopped = False
    footer_cache: dict[str, list] = {}
    try:
        for t in todo:
            sid = t["dr4"]
            reg = region_of(sid, regions)
            entry = {"dr3": t["dr3"], "dr4": sid, "label": t["label"], "region": reg, "why": "HQ-003" if t["dr3"] == HQ003_DR3 else "not delivered by route 1"}
            result["sources"].append(entry)
            if stopped:
                entry["status"] = "not_run: cap reached earlier"
                continue
            start = meter.update()
            files = [f"{CDN_EP}/data/region={reg}/{name}" for name, _ in regions[reg]]
            if not schema_done:
                sch = con.execute(f"SELECT name, type, converted_type, logical_type, num_children, repetition_type FROM parquet_schema('{files[0]}')").fetchall()
                result["schema"] = {"file": files[0], "columns": [dict(zip(("name", "type", "converted_type", "logical_type", "num_children", "repetition_type"), map(lambda v: None if v is None else str(v), r))) for r in sch]}
                kv = con.execute(f"SELECT key::VARCHAR, octet_length(value) FROM parquet_kv_metadata('{files[0]}')").fetchall()
                result["schema"]["kv_metadata_keys"] = [{"key": k, "value_bytes": int(n)} for k, n in kv]
                schema_done = True
            # footers: row-group statistics of source_id, file by file, cap checked between files
            if reg in footer_cache:
                rg_rows = footer_cache[reg]
                entry["footers_reused_from_earlier_source_in_same_region"] = True
            else:
                rg_rows = []
                for f in files:
                    before_f = meter.update()
                    if before_f >= ROUTE2_CAP:
                        stopped = True
                        break
                    rg_rows += con.execute(
                        f"SELECT file_name, row_group_id, row_group_num_rows, row_group_bytes, stats_min_value, stats_max_value, "
                        f"total_compressed_size FROM parquet_metadata('{f}') WHERE path_in_schema = 'source_id'").fetchall()
                    fb = meter.update() - before_f
                    entry.setdefault("footer_bytes_per_file", []).append(fb)
                    if fb > FOOTER_GUARD:
                        # a footer read this large means ranges are not honoured: stop before the cap is at risk
                        entry["footer_guard_tripped"] = f"{fb} bytes for one footer (guard {FOOTER_GUARD})"
                        stopped = True
                        break
                if not stopped:
                    footer_cache[reg] = rg_rows
            footer_bytes = meter.update() - start
            entry["footer_bytes"] = footer_bytes
            entry["n_files"] = len(files)
            entry["n_row_groups"] = len(rg_rows)
            if stopped:
                entry["status"] = "cap reached while reading footers"
                break
            stats_ok = all(r[4] is not None and r[5] is not None for r in rg_rows)
            entry["source_id_stats_present_in_all_row_groups"] = stats_ok
            hits = [r for r in rg_rows if r[4] is not None and int(r[4]) <= sid <= int(r[5])]
            region_bytes = sum(s for _, s in regions[reg])
            hit_files = sorted({r[0] for r in hits})
            entry["row_groups_matching"] = [{"file": r[0].rsplit("/", 1)[-1], "row_group": r[1], "rows": r[2], "source_id_min": r[4], "source_id_max": r[5], "source_id_column_compressed_bytes": r[6]} for r in hits]
            rg_sizes = {(r[0], r[1]): r[3] for r in rg_rows}
            hit_bytes = sum(rg_sizes[(r[0], r[1])] for r in hits)
            entry["matching_row_group_bytes_uncompressed_total"] = hit_bytes
            entry["region_bytes"] = region_bytes
            entry["row_group_size_median_rows"] = sorted(r[2] for r in rg_rows)[len(rg_rows) // 2] if rg_rows else None
            overlapping = sum(1 for r in rg_rows if r[4] is not None and int(r[4]) <= sid <= int(r[5]))
            entry["skippable_fraction_of_row_groups"] = round(1 - overlapping / len(rg_rows), 6) if rg_rows else None
            allows = stats_ok and bool(hits) and overlapping / len(rg_rows) < 0.5
            entry["statistics_allow_skipping_most"] = allows
            if not allows:
                entry["status"] = "rows not read: statistics do not allow skipping most of the region" if hits or not stats_ok else "rows not read: no row group's source_id range contains the id"
                continue
            if meter.total + hit_bytes > ROUTE2_CAP:
                entry["status"] = "rows not read: matching row groups would pass the cap"
                stopped = True
                continue
            before = meter.update()
            flist = "[" + ", ".join(f"'{f}'" for f in hit_files) + "]"
            entry.update(write_rows(con, f"SELECT * FROM read_parquet({flist}) WHERE source_id = {sid}", sid, reg, "route2"))
            entry["row_read_bytes"] = meter.update() - before
            entry["bytes_total"] = meter.total - start
            entry["status"] = "rows read"
            save_json(partial(out_path), result)
    except Exception as exc:  # noqa: BLE001 - recorded as a failure, evidence still written
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["deviations"].append(f"route 2 stopped by an error: {result['error']}")
    meter.update()
    result["bytes_transferred_total"] = meter.total
    result["http_requests"] = {"n": len(meter.requests), "by_status": {}, "log": meter.requests}
    for r in meter.requests:
        result["http_requests"]["by_status"][str(r["status"])] = result["http_requests"]["by_status"].get(str(r["status"]), 0) + 1
    result["cap_reached"] = meter.total >= ROUTE2_CAP or stopped
    save_json(out_path, result)
    partial(out_path).unlink(missing_ok=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"stage-a": stage_a, "stage-a-resume": stage_a_resume, "stage-b1": stage_b1, "stage-b2": stage_b2, "feasibility": feasibility}.get(cmd, lambda: sys.exit(__doc__))()
