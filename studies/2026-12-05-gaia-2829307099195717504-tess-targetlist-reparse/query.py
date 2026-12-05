#!/usr/bin/env python3
"""One final bounded retrieval with comment-aware CSV header detection."""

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
TARGET_RA, TARGET_DEC = 344.67254593, 17.70355166
LIMIT_ARCSEC = 15.0
MAX_BYTES = 20_000_000
FILES = {
    "sector56_2min": "https://tess.mit.edu/public/target_lists/2m/all_targets_S056_v1.csv",
    "sector56_20sec": "https://tess.mit.edu/public/target_lists/20s/all_targets_20s_S056_v1.csv",
    "sector83_2min": "https://tess.mit.edu/public/target_lists/2m/all_targets_S083_v1.csv",
    "sector83_20sec": "https://tess.mit.edu/public/target_lists/20s/all_targets_20s_S083_v1.csv",
}
FIRST_HASHES = {
    "sector56_2min": "1fbc0568130af3c568fa86b3705d1f0ca0ae0de73df569e647bd2d5476057d9e",
    "sector56_20sec": "ef9f42406cbf32cba26cc1a110821a1234efda5cbc44db6316306e45c7bbc63b",
    "sector83_2min": "a9f7ac1f05db35419b209548870421716edf3d5c754194d4d2ec1b4ce81d51e7",
    "sector83_20sec": "9b3270552063ed13105b6a5123e970be0130fb21d3bba2c86aaf4e14c35dd36f",
}


def norm(value: str) -> str:
    return "".join(x.lower() for x in value if x.isalnum())


def angular_sep_arcsec(ra: float, dec: float) -> float:
    ra1, dec1 = math.radians(TARGET_RA), math.radians(TARGET_DEC)
    ra2, dec2 = math.radians(ra), math.radians(dec)
    h = math.sin((dec2 - dec1) / 2) ** 2 + math.cos(dec1) * math.cos(dec2) * math.sin((ra2 - ra1) / 2) ** 2
    return 2 * math.degrees(math.asin(math.sqrt(max(0.0, min(1.0, h))))) * 3600.0


def locate_header(lines: list[str]) -> tuple[int, list[str]]:
    for i, line in enumerate(lines):
        candidate = line.strip()
        if not candidate:
            continue
        if candidate.startswith("#"):
            candidate = candidate[1:].strip()
        if "," not in candidate:
            continue
        fields = next(csv.reader([candidate], skipinitialspace=True))
        normalized = [norm(x) for x in fields]
        ra_ok = any(x == "ra" or x.startswith("radeg") or x.startswith("raicrs") or x == "raj2000" for x in normalized)
        dec_ok = any(x == "dec" or x.startswith("decdeg") or x.startswith("decicrs") or x == "dej2000" for x in normalized)
        if ra_ok and dec_ok:
            return i, fields
    raise ValueError("No comma-delimited RA/Dec header found")


def main() -> None:
    started = datetime.now(timezone.utc).isoformat()
    outputs = []
    for idx, (label, url) in enumerate(FILES.items()):
        if idx:
            time.sleep(1.0)
        status = None
        raw = b""
        error = None
        matches = []
        headers: list[str] = []
        try:
            req = Request(url, headers={"User-Agent": "ultrastronomy/target-list-parser-recheck"})
            with urlopen(req, timeout=45) as response:
                status = response.status
                raw = response.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    raise ValueError("CSV exceeded the 20 MB per-file limit")
            lines = raw.decode("utf-8-sig", errors="replace").splitlines()
            header_idx, headers = locate_header(lines)
            ra_col = next(x for x in headers if norm(x) == "ra" or norm(x).startswith("radeg") or norm(x).startswith("raicrs") or norm(x) == "raj2000")
            dec_col = next(x for x in headers if norm(x) == "dec" or norm(x).startswith("decdeg") or norm(x).startswith("decicrs") or norm(x) == "dej2000")
            reader = csv.DictReader(io.StringIO("\n".join([lines[header_idx], *lines[header_idx + 1:]])), skipinitialspace=True)
            for row in reader:
                try:
                    sep = angular_sep_arcsec(float(row[ra_col]), float(row[dec_col]))
                except (TypeError, ValueError, KeyError):
                    continue
                if sep <= LIMIT_ARCSEC:
                    selected = {
                        k: row.get(k)
                        for k in headers
                        if norm(k) in {"ticid", "tic", "targetid", "ra", "radeg", "dec", "decdeg", "tmag", "camera", "ccd", "sector", "priority"}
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
        outputs.append({
            "label": label,
            "url": url,
            "first_attempt_sha256": FIRST_HASHES[label],
            "retrieved_at_utc": started,
            "http_status": status,
            "response_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest() if raw else None,
            "error": error,
            "headers": headers,
            "n_matches_within_15_arcsec": len(matches),
            "matches": matches,
        })
    result = {
        "schema": "ultrastronomy.tess-target-list-reparse.v1",
        "target_gaia_dr3": "2829307099195717504",
        "target_position_deg": [TARGET_RA, TARGET_DEC],
        "match_radius_arcsec": LIMIT_ARCSEC,
        "files": outputs,
    }
    out = ROOT / "evidence" / "target-list-matches.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(outputs, indent=2))
    if any(f["http_status"] != 200 or f["error"] for f in outputs):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
