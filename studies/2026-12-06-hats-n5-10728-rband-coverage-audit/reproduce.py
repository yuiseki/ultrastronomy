#!/usr/bin/env python3
"""Aggregate r-band quality attrition in the preregistered p651 neighborhood."""
from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import duckdb

from ultrastronomy import data_paths

PARTITION = [5, 10000, 10728]
RA_MIN, RA_MAX = 239.7, 241.0
DEC_MIN, DEC_MAX = -31.9, -30.6
UNTIL_HMJD = 61041.0
OUT = Path(__file__).resolve().parent / "evidence" / "aggregate.json"
PQ = data_paths.hats_partition("lc", *PARTITION)


def main() -> None:
    if not PQ.is_file():
        raise FileNotFoundError(f"Required local partition is absent: {PQ}")
    con = duckdb.connect(":memory:")
    con.execute("SET threads=2; SET memory_limit='2GB';")
    rel = con.execute(
        f"""SELECT objra,objdec,lightcurve.hmjd,lightcurve.mag,
                   lightcurve.magerr,lightcurve.catflags
            FROM read_parquet('{PQ}')
            WHERE filterid=2 AND objra BETWEEN {RA_MIN} AND {RA_MAX}
              AND objdec BETWEEN {DEC_MIN} AND {DEC_MAX}"""
    )
    bins: dict[tuple[float, float], dict[str, int]] = defaultdict(
        lambda: {
            "catalogue_rows": 0,
            "non_null_finite_epochs": 0,
            "clean_epochs_before_cutoff": 0,
            "objects_ge_20_clean_epochs": 0,
            "objects_ge_100_clean_epochs": 0,
            "objects_eligible_after_magnitude_cut": 0,
        }
    )
    while rows := rel.fetchmany(64):
        for ra, dec, ts, mags, errs, flags in rows:
            key = (math.floor(float(ra) * 10) / 10, math.floor(float(dec) * 10) / 10)
            rec = bins[key]
            rec["catalogue_rows"] += 1
            finite = 0
            clean_mags: list[float] = []
            for t, mag, err, flag in zip(ts or [], mags or [], errs or [], flags or []):
                if t is None or mag is None or err is None:
                    continue
                t, mag, err = float(t), float(mag), float(err)
                if not (math.isfinite(t) and math.isfinite(mag) and math.isfinite(err)):
                    continue
                finite += 1
                if flag is None or int(flag) != 0 or t >= UNTIL_HMJD:
                    continue
                clean_mags.append(mag)
            rec["non_null_finite_epochs"] += finite
            n = len(clean_mags)
            rec["clean_epochs_before_cutoff"] += n
            if n >= 20:
                rec["objects_ge_20_clean_epochs"] += 1
            if n >= 100:
                rec["objects_ge_100_clean_epochs"] += 1
                med = sorted(clean_mags)[n // 2]
                if 15.5 <= med <= 18.2:
                    rec["objects_eligible_after_magnitude_cut"] += 1
    con.close()
    total = {key: sum(v[key] for v in bins.values()) for key in next(iter(bins.values()), {})}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "partition": PARTITION,
                "rectangle_deg": {"ra_min": RA_MIN, "ra_max": RA_MAX, "dec_min": DEC_MIN, "dec_max": DEC_MAX},
                "filterid": 2,
                "cutoff_hmjd_exclusive": UNTIL_HMJD,
                "aggregate_totals": total,
                "bins": [
                    {"ra_bin_deg": ra, "dec_bin_deg": dec, **counts}
                    for (ra, dec), counts in sorted(bins.items())
                ],
                "periods_or_fap_computed": False,
                "source_ids_written": False,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps(total, sort_keys=True))


if __name__ == "__main__":
    main()
