"""Local Gaia DR4 store: official HEALPix-partitioned VOParquet files, queried with DuckDB.

The ESA bulk-download repository (`https://cdn.gea.esac.esa.int/Gaia/gdr4/`) serves every product
as Parquet files under `<product>/data/region=<R>/sector_<NNN>/<Name>_<R>_<NNN>_<KKK>.parquet`,
with `_data_file_sizes.txt` and `_MD5SUM.txt` beside `data/`. A region is named by a HEALPix
NESTED pixel: its first character is the level-0 tile (`0`-`9`, `A`, `B`), then one base-4 digit
per level. A source's level-12 pixel is `source_id >> 35`; the source lies in the region whose name
is a prefix of that pixel's string.

The local copy keeps exactly that layout under `data_dir()/gaia-dr4/<product>/`, so files are
used as downloaded: no copy, no conversion. Every file is checked against the official size and
MD5 before it is put in place; `manifest.jsonl` records size, MD5, SHA-256, source URL and time.

Gaia data: CC BY-NC 3.0 IGO, credit ESA/Gaia/DPAC. Not committed to the repository.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import re
import threading
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Iterable

from ultrastronomy import data_paths
from ultrastronomy.hats_store import ang2pix_nest

CDN_BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4"
EPOCH = "Photometry/EpochPhotometry"
SOURCE = "GaiaSource"
TILE_CHARS = "0123456789AB"
USER_AGENT = "ultrastronomy-gaia-dr4-store"
# Times in the epoch photometry are BJD(TCB) - 2455197.5.
TIME_ZERO_BJD = 2455197.5


class ChecksumError(RuntimeError):
    pass


class BudgetError(RuntimeError):
    pass


class NotInStore(LookupError):
    pass


def default_root() -> Path:
    return data_paths.data_dir() / "gaia-dr4"


# --- regions -----------------------------------------------------------------------------------


def _pixel_string_of_index(ipix: int, level: int) -> str:
    tile = ipix >> (2 * level)
    digits = []
    for k in range(level - 1, -1, -1):
        digits.append(str((ipix >> (2 * k)) & 3))
    return TILE_CHARS[tile] + "".join(digits)


def pixel_string(source_id: int) -> str:
    """Level-12 HEALPix NESTED pixel of a Gaia source id, as tile character + 12 base-4 digits."""
    return _pixel_string_of_index(int(source_id) >> 35, 12)


def region_of(source_id: int, regions: Iterable[str]) -> str | None:
    """The region (of `regions`) that contains the source, or None."""
    s = pixel_string(source_id)
    hits = [r for r in regions if s.startswith(r)]
    return max(hits, key=len) if hits else None


# --- the official index -----------------------------------------------------------------------


@dataclass(frozen=True)
class FileEntry:
    product: str
    rel: str  # path below the product directory, e.g. data/region=7221/sector_001/...parquet
    region: str
    bytes: int
    md5: str


_REGION = re.compile(r"region=([0-9AB]+)/")


def _clean(p: str) -> str:
    return p[2:] if p.startswith("./") else p


def parse_index(product: str, sizes_txt: Path, md5_txt: Path) -> list[FileEntry]:
    """Join `_data_file_sizes.txt` and `_MD5SUM.txt`. A data file without an MD5 is an error."""
    md5 = {}
    for line in Path(md5_txt).read_text().splitlines():
        parts = line.split()
        if len(parts) == 2:
            md5[_clean(parts[1])] = parts[0].lower()
    out = []
    for line in Path(sizes_txt).read_text().splitlines():
        parts = line.split()
        if len(parts) != 2:
            continue
        rel = _clean(parts[0])
        if rel not in md5:
            raise ValueError(f"no official MD5 for {product}/{rel}")
        m = _REGION.search(rel)
        if not m:
            raise ValueError(f"no region in {rel}")
        out.append(FileEntry(product, rel, m.group(1), int(parts[1]), md5[rel]))
    return out


def load_index(product: str, root: Path | None = None) -> list[FileEntry]:
    meta = (root or default_root()) / "_meta" / product
    return parse_index(product, meta / "_data_file_sizes.txt", meta / "_MD5SUM.txt")


def files_for_regions(entries: Iterable[FileEntry], regions: Iterable[str]) -> list[FileEntry]:
    """Files of every region that overlaps one of `regions`.

    Products are partitioned differently (a small table may use coarser or finer regions), so a
    region overlaps when either name is a prefix of the other.
    """
    regions = list(regions)
    return [e for e in entries if any(e.region.startswith(r) or r.startswith(e.region) for r in regions)]


def url_of(entry: FileEntry) -> str:
    return f"{CDN_BASE}/{entry.product}/{entry.rel}"


# --- download ---------------------------------------------------------------------------------


def _manifest_path(root: Path) -> Path:
    return root / "manifest.jsonl"


def read_manifest(root: Path) -> dict[str, dict]:
    """Last record per `<product>/<rel>`."""
    path = _manifest_path(root)
    out: dict[str, dict] = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                rec = json.loads(line)
                out[f"{rec['product']}/{rec['rel']}"] = rec
    return out


_MANIFEST_LOCK = threading.Lock()


def _append_manifest(root: Path, rec: dict) -> None:
    root.mkdir(parents=True, exist_ok=True)
    with _MANIFEST_LOCK, _manifest_path(root).open("a") as fh:
        fh.write(json.dumps(rec, sort_keys=True) + "\n")


def _hashes(path: Path) -> tuple[str, str]:
    m, s = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            m.update(chunk)
            s.update(chunk)
    return m.hexdigest(), s.hexdigest()


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def fetch_file(
    entry: FileEntry,
    root: Path,
    *,
    urlopen: Callable = urllib.request.urlopen,
    timeout: float = 120.0,
) -> dict:
    """Download one file into `root/<product>/<rel>`; resume a `.part`; verify size and MD5.

    Idempotent: a file already recorded in the manifest with the official size and MD5 is not
    fetched again. A file present but not recorded is hashed and recorded if it matches.
    """
    root = Path(root)
    dest = root / entry.product / entry.rel
    part = dest.with_name(dest.name + ".part")
    key = f"{entry.product}/{entry.rel}"
    done = read_manifest(root).get(key)
    if dest.exists() and done and done.get("md5") == entry.md5 and dest.stat().st_size == entry.bytes:
        return {**done, "skipped": True}
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        have = part.stat().st_size if part.exists() else 0
        if have > entry.bytes:
            part.unlink()
            have = 0
        if have < entry.bytes:
            req = urllib.request.Request(url_of(entry), headers={"User-Agent": USER_AGENT})
            if have:
                req.add_header("Range", f"bytes={have}-")
            with urlopen(req, timeout=timeout) as resp:
                status = getattr(resp, "status", 200)
                mode = "ab" if (have and status == 206) else "wb"
                with part.open(mode) as fh:
                    while True:
                        chunk = resp.read(1 << 20)
                        if not chunk:
                            break
                        fh.write(chunk)
        if part.stat().st_size != entry.bytes:
            size = part.stat().st_size
            if size > entry.bytes:
                part.unlink()
            raise ChecksumError(f"{key}: {size} bytes, official {entry.bytes}")
        md5, sha = _hashes(part)
        if md5 != entry.md5:
            part.unlink()
            raise ChecksumError(f"{key}: MD5 {md5}, official {entry.md5}")
        part.replace(dest)
    else:
        md5, sha = _hashes(dest)
        if md5 != entry.md5 or dest.stat().st_size != entry.bytes:
            raise ChecksumError(f"{key}: local file differs from the official MD5; not replaced")
    rec = {
        **asdict(entry),
        "md5_ok": True,
        "sha256": sha,
        "source_url": url_of(entry),
        "retrieved_at_utc": _now(),
        "skipped": False,
    }
    _append_manifest(root, {k: v for k, v in rec.items() if k != "skipped"})
    return rec


def fetch_all(
    entries: list[FileEntry],
    root: Path,
    *,
    budget_bytes: int,
    urlopen: Callable = urllib.request.urlopen,
    retries: int = 3,
    backoff_sec: float = 30.0,
    log: Callable[[str], None] = lambda s: None,
    workers: int = 1,
) -> dict:
    """Fetch every entry; a failing file is retried, then reported, and the rest continue.

    Refuses before any request when the files not yet present exceed `budget_bytes`.
    """
    root = Path(root)
    man = read_manifest(root)
    todo = [e for e in entries if f"{e.product}/{e.rel}" not in man or not (root / e.product / e.rel).exists()]
    need = sum(e.bytes for e in todo)
    if need > budget_bytes:
        raise BudgetError(f"{need} bytes to fetch, budget {budget_bytes}")
    def one(i: int, e: FileEntry) -> tuple[str, dict]:
        for attempt in range(retries + 1):
            try:
                rec = fetch_file(e, root, urlopen=urlopen)
                log(f"[{i}/{len(entries)}] {'skip' if rec.get('skipped') else 'ok  '} {e.product}/{e.rel}")
                return "ok", rec
            except (urllib.error.URLError, OSError, ChecksumError, TimeoutError) as exc:
                if attempt == retries:
                    log(f"[{i}/{len(entries)}] FAIL {e.product}/{e.rel}: {exc}")
                    return "failed", {**asdict(e), "error": f"{type(exc).__name__}: {exc}", "at_utc": _now()}
                time.sleep(backoff_sec * (attempt + 1))
        raise AssertionError("unreachable")

    if workers <= 1:
        results = [one(i, e) for i, e in enumerate(entries, 1)]
    else:
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda ie: one(*ie), enumerate(entries, 1)))
    return {"ok": [r for k, r in results if k == "ok"], "failed": [r for k, r in results if k == "failed"]}


# --- queries ----------------------------------------------------------------------------------


def _local_regions(root: Path, product: str) -> list[str]:
    base = Path(root) / product / "data"
    if not base.exists():
        return []
    return sorted(p.name.split("=", 1)[1] for p in base.glob("region=*") if p.is_dir())


def _region_files(root: Path, product: str, regions: Iterable[str]) -> list[str]:
    base = Path(root) / product / "data"
    files: list[str] = []
    for r in sorted(set(regions)):
        files += sorted(str(p) for p in (base / f"region={r}").glob("sector_*/*.parquet"))
    return files


def _connect():
    import duckdb  # optional dependency: `uv sync --extra studies`

    con = duckdb.connect(":memory:")
    con.execute("SET threads=4; SET memory_limit='4GB';")
    return con


def _rows(con, sql: str, params=None) -> list[dict]:
    rel = con.execute(sql, params or [])
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, row)) for row in rel.fetchall()]


def _ident(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"bad column name {name!r}")
    return name


def query_by_source_ids(
    product: str, source_ids: Iterable[int], root: Path | None = None, columns: list[str] | None = None
) -> list[dict]:
    """Rows of `product` for the given source ids, reading only the regions that hold them.

    Raises NotInStore when an id lies in no local region of the product: absent from the store is
    not absent from Gaia DR4.
    """
    root = Path(root or default_root())
    ids = sorted({int(s) for s in source_ids})
    regions = _local_regions(root, product)
    by_region: dict[str, list[int]] = {}
    missing = []
    for s in ids:
        r = region_of(s, regions)
        (missing.append(s) if r is None else by_region.setdefault(r, []).append(s))
    if missing:
        raise NotInStore(f"{product}: no local region holds {missing}")
    files = _region_files(root, product, by_region)
    if not files or not ids:
        return []
    cols = "*" if columns is None else ", ".join(["source_id"] + [_ident(c) for c in columns if c != "source_id"])
    con = _connect()
    return _rows(
        con,
        f"SELECT {cols} FROM read_parquet(?) WHERE source_id IN (SELECT unnest(?::BIGINT[])) ORDER BY source_id",
        [files, ids],
    )


def epoch_photometry(source_ids: Iterable[int], root: Path | None = None, columns: list[str] | None = None):
    """Epoch photometry of each source as one dict of lists, ordered by `transit_id`.

    The files hold one row per transit; this gathers them. `columns` defaults to G, BP and RP
    times, fluxes, flux errors and `g_n_obs`; `transit_id` is always included.
    """
    cols = columns or [
        "g_obs_time", "g_flux", "g_flux_error", "g_n_obs",
        "bp_obs_time", "bp_flux", "bp_flux_error", "rp_obs_time", "rp_flux", "rp_flux_error",
    ]
    cols = ["transit_id"] + [c for c in cols if c not in ("source_id", "transit_id")]
    rows = query_by_source_ids(EPOCH, source_ids, root, cols)
    out: dict[int, dict] = {}
    for r in sorted(rows, key=lambda r: (r["source_id"], r["transit_id"])):
        d = out.setdefault(r["source_id"], {"source_id": r["source_id"], **{c: [] for c in cols}})
        for c in cols:
            d[c].append(r[c])
    return [out[s] for s in sorted(out)]


def _cone_regions(ra: float, dec: float, radius_deg: float, regions: list[str]) -> set[str]:
    """Local regions touched by the cone: those holding its centre or any of 72 rim points.

    Correct while the radius is small against a region (level <= 7 regions are > 0.4 deg).
    """
    pts = [(ra, dec)]
    cosd = max(math.cos(math.radians(dec)), 1e-6)
    for k in range(72):
        a = 2 * math.pi * k / 72
        pts.append((ra + radius_deg * math.sin(a) / cosd, max(-90.0, min(90.0, dec + radius_deg * math.cos(a)))))
    out = set()
    for x, y in pts:
        s = _pixel_string_of_index(ang2pix_nest(12, x % 360.0, y), 12)
        out |= {r for r in regions if s.startswith(r)}
    return out


def cone(ra: float, dec: float, radius_deg: float, root: Path | None = None, columns: list[str] | None = None):
    """GaiaSource rows within `radius_deg` of (ra, dec), nearest first, with `dist_arcsec`.

    Raises NotInStore when the cone touches no local region.
    """
    if radius_deg > 0.5:
        raise ValueError("cone radius above 0.5 deg is not supported by the region pruning")
    root = Path(root or default_root())
    regions = _cone_regions(ra, dec, radius_deg, _local_regions(root, SOURCE))
    if not regions:
        raise NotInStore(f"no local GaiaSource region at ({ra}, {dec})")
    files = _region_files(root, SOURCE, regions)
    extra = "" if columns is None else "".join(f", {_ident(c)}" for c in columns if c not in ("source_id", "ra", "dec"))
    cosd = max(math.cos(math.radians(dec)), 1e-6)
    dra = min(180.0, radius_deg / cosd)
    con = _connect()
    sql = f"""
        SELECT source_id, ra, dec{extra},
               degrees(2 * asin(sqrt(pow(sin(radians(dec - ?) / 2), 2)
                 + cos(radians(dec)) * cos(radians(?)) * pow(sin(radians(ra - ?) / 2), 2)))) * 3600 AS dist_arcsec
        FROM read_parquet(?)
        WHERE dec BETWEEN ? AND ?
          AND (abs(ra - ?) <= ? OR abs(ra - ?) >= 360 - ?)
        """
    rows = _rows(con, f"SELECT * FROM ({sql}) WHERE dist_arcsec <= ? ORDER BY dist_arcsec",
                 [dec, dec, ra, files, dec - radius_deg, dec + radius_deg, ra, dra, ra, dra, radius_deg * 3600])
    return rows
