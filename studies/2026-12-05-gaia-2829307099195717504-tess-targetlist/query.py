#!/usr/bin/env python3
"""Inspect only the four official TESS target-list CSVs named in plan.md."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
TARGET_RA = 344.67254593
TARGET_DEC = 17.70355166
LIMIT_ARCSEC = 15.0
MAX_BYTES = 20_000_000
FILES = {
    "sector56_2min": "https://tess.mit.edu/public/target_lists/2m/all_targets_S056_v1.csv",
    "sector56_20sec": "https://tess.mit.edu/public/target_lists/20s/all_targets_20s_S056_v1.csv",
    "sector83_2min": "https://tess.mit.edu/public/target_lists/2m/all_targets_S083_v1.csv",
    "sector83_20sec": "https://tess.mit.edu/public/target_lists/20s/all_targets_20s_S083_v1.csv",
}


def angular_sep_arcsec(ra: float, dec: float) -> float:
    ra1, dec1 = math.radians(TARGET_RA), math.radians(TARGET_DEC)
    ra2, dec2 = math.radians(ra), math.radians(dec)
    cos_sep = math.sin(dec1) * math.sin(dec2) + math.cos(dec1) * math.cos(dec2) * math.cos(ra1 - ra2)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos_sep)))) * 3600.0


def normalized(name: str) -> str:
    return "".join(ch.lower() for ch in name if ch.isalnum())


def find_column(fields: list[str], choices: tuple[str, ...]) -> str | None:
    by_norm = {normalized(x): x for x in fields}
    for c in choices:
        if normalized(c) in by_norm:
            return by_norm[normalized(c)]
    return None


def main() -> None:
    retrieved = datetime.now(timezone.utc).isoformat()
    file_results = []
    for idx, (label, url) in enumerate(FILES.items()):
        if idx:
            time.sleep(1.0)
        status = None
        raw = b""
        error = None
        matches = []
        fields: list[str] = []
        try:
            req = Request(url, headers={"User-Agent": "ultrastronomy/target-list-feasibility"})
            with urlopen(req, timeout=45) as response:
                status = response.status
                raw = response.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    raise ValueError("CSV exceeded the 20 MB per-file limit")
            reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
            fields = reader.fieldnames or []
            ra_col = find_column(fields, ("RA", "RA_deg", "ra_degrees"))
            dec_col = find_column(fields, ("Dec", "DEC_deg", "dec_degrees"))
            if ra_col is None or dec_col is None:
                raise ValueError(f"No RA/Dec columns; headers={fields[:30]}")
            for row in reader:
                try:
                    sep = angular_sep_arcsec(float(row[ra_col]), float(row[dec_col]))
                except (TypeError, ValueError):
                    continue
                if sep <= LIMIT_ARCSEC:
                    selected = {
                        k: row.get(k)
                        for k in fields
                        if normalized(k) in {
                            "ticid", "tic", "targetid", "ra", "radeg", "dec", "decdeg",
                            "tmag", "camera", "ccd", "sector", "priority", "cadence",
                        }
                    }
                    selected["separation_arcsec"] = round(sep, 4)
                    matches.append(selected)
        except Exception as exc:
            error = f"{type(exc).__name__}: {str(exc)[:500]}"
            if hasattr(exc, "code"):
                status = exc.code
                try:
                    raw = exc.read(MAX_BYTES + 1)
                except Exception:
                    pass
        file_results.append({
            "label": label,
            "url": url,
            "retrieved_at_utc": retrieved,
            "http_status": status,
            "response_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest() if raw else None,
            "error": error,
            "headers": fields,
            "n_matches_within_15_arcsec": len(matches),
            "matches": matches,
        })

    out = ROOT / "evidence" / "target-list-matches.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "schema": "ultrastronomy.tess-target-list.v1",
        "target_gaia_dr3": "2829307099195717504",
        "target_position_deg": [TARGET_RA, TARGET_DEC],
        "match_radius_arcsec": LIMIT_ARCSEC,
        "files": file_results,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps([
        {k: f[k] for k in ("label", "http_status", "response_bytes", "sha256", "error", "headers", "n_matches_within_15_arcsec", "matches")}
        for f in file_results
    ], indent=2))
    if any(f["http_status"] != 200 or f["error"] for f in file_results):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
