"""Local-first ZTF DR24 HATS / Parquet shared store.

Allows multiple agents and runs on the same machine to share immutable,
MD5-verified ZTF DR24 HATS partitions stored under a single local directory
(`$ULTRA_HATS_DIR`, default `$ULTRA_DATA_DIR/hats/ztf_dr24`; see `data_paths`),
querying them completely offline via DuckDB.

Dataset DOI: 10.26131/IRSA598 (ZTF DR24 Lightcurves / Objects on AWS Open Data).
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

from ultrastronomy import data_paths

DEFAULT_S3_BASE = "s3://ipac-irsa-ztf/ztf/enhanced/dr24"
DATASET_DOI = "10.26131/IRSA598"
DATA_RELEASE = "ZTF DR24"
BAD_CATFLAGS_MASK = 32768


def default_store_dir() -> Path:
    """`$ULTRA_HATS_DIR`, else `$ULTRA_DATA_DIR/hats/ztf_dr24` (see `data_paths`)."""
    return data_paths.hats_dir()


def _spread_bits(v: int) -> int:
    v &= 0xFFFFFFFF
    v = (v | (v << 16)) & 0x0000FFFF0000FFFF
    v = (v | (v << 8)) & 0x00FF00FF00FF00FF
    v = (v | (v << 4)) & 0x0F0F0F0F0F0F0F0F
    v = (v | (v << 2)) & 0x3333333333333333
    v = (v | (v << 1)) & 0x5555555555555555
    return v


def ang2pix_nest(order: int, ra_deg: float, dec_deg: float) -> int:
    """HEALPix NESTED pixel index for (ra_deg, dec_deg) at given `order` (Gorski et al. 2005)."""
    nside = 1 << order
    z = math.sin(math.radians(dec_deg))
    za = abs(z)
    tt = (ra_deg % 360.0) / 90.0
    if za <= 2.0 / 3.0:
        temp1 = nside * (0.5 + tt)
        temp2 = nside * z * 0.75
        jp = int(temp1 - temp2)
        jm = int(temp1 + temp2)
        ifp = jp >> order
        ifm = jm >> order
        face = (ifp | 4) if ifp == ifm else (ifp if ifp < ifm else ifm + 8)
        ix = jm & (nside - 1)
        iy = nside - (jp & (nside - 1)) - 1
    else:
        ntt = min(int(tt), 3)
        tp = tt - ntt
        tmp = nside * math.sqrt(3.0 * (1.0 - za))
        jp = min(int(tp * tmp), nside - 1)
        jm = min(int((1.0 - tp) * tmp), nside - 1)
        if z >= 0:
            face, ix, iy = ntt, nside - jm - 1, nside - jp - 1
        else:
            face, ix, iy = ntt + 8, jp, jm
    return (face << (2 * order)) + _spread_bits(ix) + (_spread_bits(iy) << 1)


def find_partition(partition_info_csv: Path, ra_deg: float, dec_deg: float) -> tuple[int, int, int] | None:
    """Return `(Norder, Dir, Npix)` covering `(ra_deg, dec_deg)` from a HATS `partition_info.csv`."""
    parts: set[tuple[int, int]] = set()
    orders: set[int] = set()
    with partition_info_csv.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            o, p = int(row["Norder"]), int(row["Npix"])
            parts.add((o, p))
            orders.add(o)
    for o in sorted(orders):
        p = ang2pix_nest(o, ra_deg, dec_deg)
        if (o, p) in parts:
            return o, (p // 10000) * 10000, p
    return None


def expected_md5(md5sums_txt: Path, rel_path: str) -> str | None:
    """Look up the official MD5 checksum for `rel_path` in IRSA's `md5sums.txt`."""
    for line in md5sums_txt.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[1].lstrip("./") == rel_path.lstrip("./"):
            return parts[0].lower()
    return None


def verify_md5(file_path: Path, expected: str) -> bool:
    """Stream-verify the MD5 checksum of a local Parquet partition."""
    h = hashlib.md5()
    with file_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().lower() == expected.lower()


def storage_usage_bytes(store_dir: Path) -> int:
    if not store_dir.exists():
        return 0
    return sum(p.stat().st_size for p in store_dir.rglob("*") if p.is_file())


def partition_path(store_dir: Path, dataset: str, norder: int, dir_num: int, npix: int) -> Path:
    return store_dir / dataset / "dataset" / f"Norder={norder}" / f"Dir={dir_num}" / f"Npix={npix}" / "part0.snappy.parquet"


def _run_duckdb_json(sql: str) -> list[dict]:
    """Execute a read-only DuckDB query with bounded threads/memory and return JSON rows."""
    full_sql = f"SET threads=4; SET memory_limit='4GB'; {sql}"
    try:
        import duckdb  # type: ignore
        con = duckdb.connect(":memory:")
        con.execute("SET threads=4; SET memory_limit='4GB';")
        rel = con.execute(sql)
        cols = [d[0] for d in rel.description]
        return [dict(zip(cols, row)) for row in rel.fetchall()]
    except ImportError:
        py_script = (
            "import duckdb, json, sys\n"
            "con = duckdb.connect(':memory:')\n"
            "con.execute(\"SET threads=4; SET memory_limit='4GB';\")\n"
            "rel = con.execute(sys.argv[1])\n"
            "cols = [d[0] for d in rel.description]\n"
            "print(json.dumps([dict(zip(cols, row)) for row in rel.fetchall()]))\n"
        )
        py_bin = os.environ.get("ULTRA_DUCKDB_PYTHON", str(Path(sys.base_prefix) / "bin" / "python3"))
        proc = subprocess.run(
            [py_bin, "-c", py_script, sql],
            capture_output=True,
            text=True,
            check=True,
        )
        out = proc.stdout.strip()
        return json.loads(out) if out else []


def _clean_lc_rows(rec: dict, *, until_hmjd: float | None, catflags_mask: int) -> list[list[float]]:
    hmjd = rec.get("hmjd") or []
    mag = rec.get("mag") or []
    magerr = rec.get("magerr") or []
    catflags = rec.get("catflags") or []
    rows = []
    for t, m, e, cf in zip(hmjd, mag, magerr, catflags):
        if t is None or m is None or e is None or cf is None:
            continue
        if (int(cf) & catflags_mask) != 0:
            continue
        if until_hmjd is not None and float(t) >= until_hmjd:
            continue
        rows.append([float(t), float(m), float(e)])
    rows.sort()
    return rows


def query_by_id_lc(
    parquet_path: Path,
    objectids: list[int],
    *,
    until_hmjd: float | None = None,
    catflags_mask: int = BAD_CATFLAGS_MASK,
) -> dict[int, dict]:
    """Offline lookup of light curves by `objectid` in a local HATS Parquet partition."""
    if not objectids:
        return {}
    id_list = ", ".join(str(int(i)) for i in objectids)
    sql = (
        f"SELECT objectid, filterid, objra, objdec, nepochs, "
        f"lightcurve.hmjd AS hmjd, lightcurve.mag AS mag, "
        f"lightcurve.magerr AS magerr, lightcurve.catflags AS catflags "
        f"FROM read_parquet('{parquet_path}') "
        f"WHERE objectid IN ({id_list})"
    )
    out = {}
    for rec in _run_duckdb_json(sql):
        rows = _clean_lc_rows(rec, until_hmjd=until_hmjd, catflags_mask=catflags_mask)
        out[int(rec["objectid"])] = {
            "objectid": int(rec["objectid"]),
            "filterid": int(rec["filterid"]),
            "ra": float(rec["objra"]),
            "dec": float(rec["objdec"]),
            "nepochs_raw": int(rec["nepochs"]),
            "rows": rows,
        }
    return out


def query_cone_lc(
    parquet_path: Path,
    ra_deg: float,
    dec_deg: float,
    radius_deg: float,
    *,
    filterid: int = 2,
    min_epochs: int = 50,
    until_hmjd: float | None = None,
    catflags_mask: int = BAD_CATFLAGS_MASK,
    limit: int = 5000,
) -> list[dict]:
    """Offline Cone Search + filter/epoch cut on a local HATS lightcurve Parquet partition."""
    cos_dec = max(math.cos(math.radians(dec_deg)), 1e-6)
    dra = radius_deg / cos_dec
    sql = (
        f"SELECT objectid, filterid, objra, objdec, nepochs, "
        f"lightcurve.hmjd AS hmjd, lightcurve.mag AS mag, "
        f"lightcurve.magerr AS magerr, lightcurve.catflags AS catflags "
        f"FROM read_parquet('{parquet_path}') "
        f"WHERE filterid = {int(filterid)} "
        f"AND nepochs >= {int(min_epochs)} "
        f"AND objdec BETWEEN {dec_deg - radius_deg} AND {dec_deg + radius_deg} "
        f"AND objra BETWEEN {ra_deg - dra} AND {ra_deg + dra} "
        f"AND (pow((objra - {ra_deg}) * {cos_dec}, 2) + pow(objdec - {dec_deg}, 2)) <= {radius_deg * radius_deg} "
        f"LIMIT {int(limit)}"
    )
    out = []
    for rec in _run_duckdb_json(sql):
        rows = _clean_lc_rows(rec, until_hmjd=until_hmjd, catflags_mask=catflags_mask)
        if len(rows) < min_epochs:
            continue
        out.append({
            "objectid": int(rec["objectid"]),
            "filterid": int(rec["filterid"]),
            "ra": float(rec["objra"]),
            "dec": float(rec["objdec"]),
            "nepochs_raw": int(rec["nepochs"]),
            "rows": rows,
        })
    return out


def query_cone_objects(
    parquet_path: Path,
    ra_deg: float,
    dec_deg: float,
    radius_deg: float,
    *,
    filtercode: str | None = "zr",
    mag_range: tuple[float, float] | None = None,
    min_ngoodobs: int = 0,
    limit: int = 5000,
) -> list[dict]:
    """Offline Cone Search + filter/magnitude/epoch cut on a local HATS Objects Parquet partition."""
    cos_dec = max(math.cos(math.radians(dec_deg)), 1e-6)
    dra = radius_deg / cos_dec
    clauses = [
        f"dec BETWEEN {dec_deg - radius_deg} AND {dec_deg + radius_deg}",
        f"ra BETWEEN {ra_deg - dra} AND {ra_deg + dra}",
        f"(pow((ra - {ra_deg}) * {cos_dec}, 2) + pow(dec - {dec_deg}, 2)) <= {radius_deg * radius_deg}",
    ]
    if filtercode is not None:
        clauses.append(f"filtercode = '{filtercode}'")
    if mag_range is not None:
        clauses.append(f"medianmag BETWEEN {mag_range[0]} AND {mag_range[1]}")
    if min_ngoodobs > 0:
        clauses.append(f"ngoodobs >= {int(min_ngoodobs)}")
    sql = (
        "SELECT oid, ra, dec, filtercode, medianmag, medmagerr, ngoodobs, nobs "
        f"FROM read_parquet('{parquet_path}') "
        "WHERE " + " AND ".join(clauses) + f" LIMIT {int(limit)}"
    )
    return _run_duckdb_json(sql)
