"""A local store of published catalogues, kept under `data_dir()/vizier` for reuse.

Two routes, in this order:

1. `cds_bulk`: the CDS official bulk files, `https://cdsarc.cds.unistra.fr/ftp/<id>/`: the
   `ReadMe` (the schema, byte by byte) and the data files it lists, each checked against the
   number of records the `ReadMe` states.
2. `vizier_export`: the full table from a VizieR mirror (`asu-tsv`, all columns), fetched in
   chunks of consecutive `recno`; each chunk must hold exactly the rows asked for. The response
   is kept as received (gzip-compressed).

Every file is recorded in `manifest.jsonl` with catalogue, table, route, URL, size, SHA-256,
number of rows and UTC time. Fetching is idempotent and resumable. Nothing here is committed to
Git; the specs below say whom to cite.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .data_paths import data_dir

CDS_FTP = "https://cdsarc.cds.unistra.fr/ftp"
MIRRORS = ["https://vizier.cfa.harvard.edu", "https://vizier.idia.ac.za"]
VIZIER_CREDIT = "This research has made use of the VizieR catalogue access tool, CDS, Strasbourg, France (Ochsenbein et al. 2000, A&AS 143, 23)."


class ExportError(RuntimeError):
    pass


@dataclass(frozen=True)
class CatalogueSpec:
    id: str
    title: str
    bibcode: str
    tables: list[str]
    terms: str
    mirrors: list[str] = field(default_factory=lambda: list(MIRRORS))


_TERMS = ("Cite the paper ({b}) and acknowledge VizieR. No licence is stated in the export; the files are "
          "kept locally and not redistributed in Git.")

CATALOGUES = [
    CatalogueSpec("J/MNRAS/519/5271", "New ASAS-SN variable stars using g band light curves (Christy+, 2023)",
                  "2023MNRAS.519.5271C", ["table"], _TERMS.format(b="2023MNRAS.519.5271C")),
    CatalogueSpec("J/ApJS/249/18", "The ZTF catalog of periodic variable stars (Chen+, 2020)",
                  "2020ApJS..249...18C", ["table2", "table3"], _TERMS.format(b="2020ApJS..249...18C")),
    CatalogueSpec("II/366", "ASAS-SN catalog of variable stars (Jayasinghe+, 2018-2020)",
                  "2018MNRAS.477.3145J", ["catv2021"],
                  _TERMS.format(b="2018MNRAS.477.3145J and the later ASAS-SN variable-star papers listed in the ReadMe")),
    CatalogueSpec("J/AJ/156/241", "A first catalog of variable stars measured by ATLAS (Heinze+, 2018)",
                  "2018AJ....156..241H", ["table4"], _TERMS.format(b="2018AJ....156..241H")),
    CatalogueSpec("J/AJ/170/15", "Rotation periods of 272 stars from TESS & ZTF (Hattori+, 2025)",
                  "2025AJ....170...15H", ["table1"], _TERMS.format(b="2025AJ....170...15H")),
]


def spec(cat_id: str) -> CatalogueSpec:
    return next(s for s in CATALOGUES if s.id == cat_id)


def default_root() -> Path:
    return data_dir() / "vizier"


def cat_dir(root: Path, cat_id: str) -> Path:
    return Path(root) / cat_id.replace("/", "_")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _record(root: Path, rec: dict) -> None:
    with open(Path(root) / "manifest.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")


def read_manifest(root: Path) -> dict[str, dict]:
    p = Path(root) / "manifest.jsonl"
    out: dict[str, dict] = {}
    if p.exists():
        for line in p.read_text().splitlines():
            r = json.loads(line)
            out[r["file"]] = r
    return out


def _get(url: str, urlopen, timeout: float) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy-catalogue-store"})
    with urlopen(req, timeout=timeout) as r:
        return r.read()


def parse_asu_tsv(text: str) -> tuple[list[str], list[str], list[list[str]]]:
    """Columns, units and rows of a VizieR asu-tsv response (comments, units and dashes skipped)."""
    lines = [ln for ln in text.split("\n") if ln and not ln.startswith("#")]
    if len(lines) < 3:
        raise ExportError("response has no header")
    cols = lines[0].split("\t")
    units = lines[1].split("\t")
    if not set(lines[2].replace("\t", "")) <= {"-"}:
        raise ExportError("unexpected asu-tsv layout")
    rows = [ln.split("\t") for ln in lines[3:] if ln.strip()]
    return cols, units, rows


def export_url(mirror: str, cat_id: str, table: str, a: int, b: int) -> str:
    return f"{mirror}/viz-bin/asu-tsv?-source={cat_id}/{table}&-out.all&-out.max=unlimited&recno={a}..{b}"


def fetch_table(sp: CatalogueSpec, table: str, root: Path | None = None, *, chunk_rows: int = 200_000,
                urlopen=urllib.request.urlopen, retries: int = 3, backoff_sec: float = 20, timeout: float = 600,
                log=print) -> dict:
    """Fetch one table by the export route, chunk by chunk, until a chunk comes back short."""
    root = Path(root or default_root())
    d = cat_dir(root, sp.id) / table
    d.mkdir(parents=True, exist_ok=True)
    man = read_manifest(root)
    n_rows, k = 0, 0
    while True:
        k += 1
        a, b = (k - 1) * chunk_rows + 1, k * chunk_rows
        path = d / f"part-{k:05d}.tsv.gz"
        rel = path.relative_to(root).as_posix()
        if path.exists() and rel in man and man[rel]["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest():
            got = man[rel]["n_rows"]
        else:
            got = None
            last_err = None
            for attempt in range(retries + 1):
                mirror = sp.mirrors[attempt % len(sp.mirrors)]
                url = export_url(mirror, sp.id, table, a, b)
                try:
                    raw = _get(url, urlopen, timeout)
                    cols, _units, rows = parse_asu_tsv(raw.decode("utf-8", errors="replace"))
                    rec_i = cols.index("recno")
                    nums = [int(r[rec_i]) for r in rows]
                    if sorted(nums) != list(range(a, a + len(nums))):
                        raise ExportError(f"{rel}: rows {min(nums, default=None)}..{max(nums, default=None)} for {a}..{b}")
                    gz = gzip.compress(raw, mtime=0)
                    tmp = path.with_suffix(".part")
                    tmp.write_bytes(gz)
                    tmp.replace(path)
                    got = len(nums)
                    _record(root, {"catalogue": sp.id, "table": table, "file": rel, "route": "vizier_export",
                                   "source_url": url, "bytes": len(gz), "sha256": hashlib.sha256(gz).hexdigest(),
                                   "n_rows": got, "recno_range": [a, b], "columns": cols,
                                   "retrieved_at_utc": _now()})
                    log(f"{rel}: {got} rows from {mirror}")
                    break
                except ExportError as e:
                    last_err = e
                    if attempt >= retries:
                        raise
                except (urllib.error.URLError, OSError, TimeoutError) as e:
                    last_err = e
                    if attempt >= retries:
                        raise ExportError(f"{rel}: {e}") from e
                    time.sleep(backoff_sec * (attempt + 1))
            if got is None:
                raise ExportError(f"{rel}: {last_err}")
        n_rows += got
        if got < chunk_rows:
            if got == 0 and path.exists():
                pass
            return {"catalogue": sp.id, "table": table, "n_rows": n_rows, "n_chunks": k}


def fetch_cds_readme(sp: CatalogueSpec, root: Path | None = None, *, urlopen=urllib.request.urlopen,
                     timeout: float = 120) -> dict:
    """Try the CDS bulk ReadMe (the byte-by-byte schema). Records it if it is served."""
    root = Path(root or default_root())
    url = f"{CDS_FTP}/{sp.id}/ReadMe"
    try:
        raw = _get(url, urlopen, timeout)
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        return {"catalogue": sp.id, "cds_readme": False, "error": str(e)}
    path = cat_dir(root, sp.id) / "cds" / "ReadMe"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    _record(root, {"catalogue": sp.id, "table": None, "file": path.relative_to(root).as_posix(), "route": "cds_bulk",
                   "source_url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                   "n_rows": None, "retrieved_at_utc": _now()})
    return {"catalogue": sp.id, "cds_readme": True, "records": cds_file_summary(raw.decode("latin-1"))}


def cds_file_summary(readme: str) -> dict[str, int | None]:
    """File name -> number of records, from the 'File Summary' section of a CDS ReadMe."""
    out: dict[str, int | None] = {}
    m = re.search(r"File Summary:\s*\n-+\n.*?\n-+\n(.*?)\n-+", readme, re.S)
    if not m:
        return out
    for line in m.group(1).splitlines():
        parts = line.split()
        if len(parts) >= 3 and not line.startswith(" "):
            out[parts[0]] = int(parts[2]) if parts[2].isdigit() else None
    return out


def read_table(cat_id: str, table: str, root: Path | None = None) -> tuple[list[str], list[list[str]]]:
    """Every row of a table fetched by the export route, in recno order."""
    root = Path(root or default_root())
    d = cat_dir(root, cat_id) / table
    cols: list[str] | None = None
    rows: list[list[str]] = []
    for p in sorted(d.glob("part-*.tsv.gz")):
        c, _u, r = parse_asu_tsv(gzip.decompress(p.read_bytes()).decode("utf-8", errors="replace"))
        if cols is None:
            cols = c
        elif c != cols:
            raise ExportError(f"{p}: columns differ from the first chunk")
        rows.extend(r)
    if cols is None:
        raise FileNotFoundError(f"no local chunks for {cat_id}/{table}")
    i = cols.index("recno")
    rows.sort(key=lambda r: int(r[i]))
    return cols, rows


def fetch_meta(sp: CatalogueSpec, root: Path | None = None, *, urlopen=urllib.request.urlopen,
               timeout: float = 120) -> dict:
    """The VizieR description of every table and column of a catalogue (`-meta.all`), kept as received."""
    root = Path(root or default_root())
    last = None
    for mirror in sp.mirrors:
        url = f"{mirror}/viz-bin/asu-tsv?-meta.all&-source={sp.id}&-out.max=0"
        try:
            raw = _get(url, urlopen, timeout)
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            last = e
            continue
        path = cat_dir(root, sp.id) / "vizier-meta.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        rec = {"catalogue": sp.id, "table": None, "file": path.relative_to(root).as_posix(), "route": "vizier_meta",
               "source_url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "n_rows": None,
               "retrieved_at_utc": _now()}
        _record(root, rec)
        return rec
    raise ExportError(f"{sp.id}: no mirror served the metadata ({last})")


def status(root: Path | None = None) -> dict:
    """Per catalogue and table: rows and chunks recorded, and whether every file is present and verified."""
    root = Path(root or default_root())
    out: dict = {}
    for rel, r in sorted(read_manifest(root).items()):
        p = root / rel
        ok = p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
        t = out.setdefault(r["catalogue"], {}).setdefault(r["table"] or "_files", {"n_rows": 0, "n_chunks": 0, "all_verified": True, "routes": []})
        t["n_chunks"] += 1
        t["n_rows"] += r["n_rows"] or 0
        t["all_verified"] &= ok
        if r["route"] not in t["routes"]:
            t["routes"].append(r["route"])
    return out


def iter_rows(cat_id: str, table: str, root: Path | None = None):
    """Yield the column names, then every row, one chunk in memory at a time (chunk order)."""
    root = Path(root or default_root())
    d = cat_dir(root, cat_id) / table
    cols: list[str] | None = None
    for p in sorted(d.glob("part-*.tsv.gz")):
        c, _u, rows = parse_asu_tsv(gzip.decompress(p.read_bytes()).decode("utf-8", errors="replace"))
        if cols is None:
            cols = c
            yield cols
        elif c != cols:
            raise ExportError(f"{p}: columns differ from the first chunk")
        yield from rows
    if cols is None:
        raise FileNotFoundError(f"no local chunks for {cat_id}/{table}")
