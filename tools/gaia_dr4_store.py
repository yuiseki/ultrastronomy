#!/usr/bin/env python3
"""Keep a local copy of Gaia DR4 regions: index, fetch (resumable, MD5-checked), status, schema.

    uv run python tools/gaia_dr4_store.py meta
    uv run python tools/gaia_dr4_store.py plan  --regions studies/2026-12-07-gaia-dr4-local-store/regions.json
    uv run python tools/gaia_dr4_store.py fetch --regions ... --budget-gb 60
    uv run python tools/gaia_dr4_store.py status --regions ... [--out evidence/store-status.json]
    uv run python tools/gaia_dr4_store.py schema --out evidence/schemas.json

Data go to `data_dir()/gaia-dr4/` (default `tmp/data/gaia-dr4/`), in the official layout. Logs go
to `tmp/gaia-dr4-store/`. Run under the repository's memory and CPU limits.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from ultrastronomy import gaia_dr4  # noqa: E402

LOG_DIR = REPO / "tmp" / "gaia-dr4-store"

# Small tables first, so they are usable before the epoch photometry finishes.
PRODUCTS = [
    "GaiaSource",
    "SpuriousSignal",
    "All-source/AllSourceFlags",
    "Cross_match/Dr3Neighbourhood",
    "Variability/VariClassifierResult",
    "Variability/VariSummary",
    "Variability/VariRotationModulation",
    "Variability/VariEclipsingBinary",
    "Variability/VariRrlyrae",
    "Variability/VariShortTimescale",
    "Variability/VariCepheid",
    "Variability/VariLongPeriodVariable",
    "Photometry/EpochPhotometry",
]


def _regions(path: str) -> list[str]:
    return list(json.loads(Path(path).read_text())["regions"])


def _selected(root: Path, regions: list[str], products: list[str]) -> list[gaia_dr4.FileEntry]:
    out = []
    for p in products:
        out += gaia_dr4.files_for_regions(gaia_dr4.load_index(p, root), regions)
    return out


def cmd_meta(a) -> None:
    root = Path(a.root)
    for p in a.products:
        d = root / "_meta" / p
        d.mkdir(parents=True, exist_ok=True)
        for name in ("_data_file_sizes.txt", "_MD5SUM.txt"):
            req = urllib.request.Request(f"{gaia_dr4.CDN_BASE}/{p}/{name}",
                                         headers={"User-Agent": gaia_dr4.USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as r:
                (d / name).write_bytes(r.read())
        print(p, "ok")


def cmd_plan(a) -> None:
    root = Path(a.root)
    regions = _regions(a.regions)
    total = 0
    for p in a.products:
        sel = gaia_dr4.files_for_regions(gaia_dr4.load_index(p, root), regions)
        b = sum(e.bytes for e in sel)
        total += b
        print(f"{p:40s} {len(sel):4d} files {b / 1e9:8.2f} GB")
    print(f"{'total':40s} {total / 1e9:19.2f} GB")


def cmd_fetch(a) -> None:
    root = Path(a.root)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entries = _selected(root, _regions(a.regions), a.products)
    log = (LOG_DIR / "fetch.log").open("a")

    def say(s: str) -> None:
        log.write(s + "\n")
        log.flush()

    say(f"== start {gaia_dr4._now()} files={len(entries)} bytes={sum(e.bytes for e in entries)}")
    res = gaia_dr4.fetch_all(entries, root, budget_bytes=int(a.budget_gb * 1e9), log=say,
                              workers=a.workers)
    say(f"== done {gaia_dr4._now()} ok={len(res['ok'])} failed={len(res['failed'])}")
    (LOG_DIR / "last-failures.json").write_text(json.dumps(res["failed"], indent=1))
    print(json.dumps({"ok": len(res["ok"]), "failed": len(res["failed"])}))
    sys.exit(1 if res["failed"] else 0)


def cmd_status(a) -> None:
    root = Path(a.root)
    regions = _regions(a.regions)
    man = gaia_dr4.read_manifest(root)
    report = {"regions": regions, "products": {}}
    for p in a.products:
        sel = gaia_dr4.files_for_regions(gaia_dr4.load_index(p, root), regions)
        have = [e for e in sel if f"{p}/{e.rel}" in man and (root / p / e.rel).exists()
                and (root / p / e.rel).stat().st_size == e.bytes]
        report["products"][p] = {
            "files_expected": len(sel), "files_present_verified": len(have),
            "bytes_expected": sum(e.bytes for e in sel), "bytes_present": sum(e.bytes for e in have),
            "regions_in_product": sorted({e.region for e in sel}),
        }
    report["complete"] = all(v["files_expected"] == v["files_present_verified"] for v in report["products"].values())
    report["manifest_records"] = len(man)
    report["source"] = gaia_dr4.CDN_BASE
    txt = json.dumps(report, indent=1, sort_keys=True)
    if a.out:
        Path(a.out).write_text(txt + "\n")
    print(txt)


def cmd_schema(a) -> None:
    import duckdb

    root = Path(a.root)
    out = {}
    for p in a.products:
        files = sorted((root / p / "data").glob("region=*/sector_*/*.parquet"))
        if not files:
            continue
        con = duckdb.connect()
        rows = con.execute("SELECT name, type, repetition_type FROM parquet_schema(?) WHERE name <> 'schema'",
                           [str(files[0])]).fetchall()
        meta = con.execute("SELECT num_rows, num_row_groups FROM parquet_file_metadata(?)", [str(files[0])]).fetchone()
        out[p] = {"example_file": str(files[0].relative_to(root)), "num_rows": meta[0], "num_row_groups": meta[1],
                  "columns": [{"name": r[0], "type": r[1], "repetition": r[2]} for r in rows]}
    txt = json.dumps(out, indent=1)
    if a.out:
        Path(a.out).write_text(txt + "\n")
    print(txt[:2000])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(gaia_dr4.default_root()))
    ap.add_argument("--products", nargs="+", default=PRODUCTS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("meta")
    for name in ("plan", "fetch", "status"):
        s = sub.add_parser(name)
        s.add_argument("--regions", required=True)
        if name == "fetch":
            s.add_argument("--budget-gb", type=float, required=True)
            s.add_argument("--workers", type=int, default=4)
        if name == "status":
            s.add_argument("--out")
    s = sub.add_parser("schema")
    s.add_argument("--out")
    a = ap.parse_args()
    {"meta": cmd_meta, "plan": cmd_plan, "fetch": cmd_fetch, "status": cmd_status, "schema": cmd_schema}[a.cmd](a)


if __name__ == "__main__":
    main()
