"""Where local survey data lives, named by environment variables, never by a machine's absolute path.

- `ULTRA_DATA_DIR`: the root of all local data (default: `tmp/data` in this repository's checkout;
  `tmp/` is ignored by git and holds everything that is not tracked).
- `ULTRA_HATS_DIR`: the ZTF DR24 HATS store (default: `$ULTRA_DATA_DIR/hats/ztf_dr24`).
- `ULTRA_ATLAS_DIR`: downloaded ATLAS forced-photometry files (default: `$ULTRA_DATA_DIR/atlas`).

Records name ATLAS files relative to the ATLAS directory (e.g. `job5424357.txt`) and HATS
partitions relative to the HATS store; `resolve_atlas_file` turns a recorded name into a path.
"""

from __future__ import annotations

import os
from pathlib import Path


def repo_tmp_dir() -> Path:
    """`tmp/` of the checkout this module runs from: the place for every untracked file."""
    return Path(__file__).resolve().parents[2] / "tmp"


def data_dir() -> Path:
    env = os.environ.get("ULTRA_DATA_DIR", "").strip()
    return Path(env).expanduser() if env else repo_tmp_dir() / "data"


def hats_dir() -> Path:
    env = os.environ.get("ULTRA_HATS_DIR", "").strip()
    return Path(env).expanduser() if env else data_dir() / "hats" / "ztf_dr24"


def atlas_dir() -> Path:
    env = os.environ.get("ULTRA_ATLAS_DIR", "").strip()
    return Path(env).expanduser() if env else data_dir() / "atlas"


def hats_partition(dataset: str, norder: int, dir_num: int, npix: int) -> Path:
    """Path of one HATS Parquet partition (`dataset` is `lc` or `objects`) in the local store."""
    return hats_dir() / dataset / "dataset" / f"Norder={norder}" / f"Dir={dir_num}" / f"Npix={npix}" / "part0.snappy.parquet"


def resolve_atlas_file(local_file: str | os.PathLike[str]) -> Path:
    """Resolve a recorded ATLAS file name against the ATLAS data directory.

    A relative name (the form recorded from 2026-12-02 on) is joined to `atlas_dir()`.
    An absolute path recorded earlier is returned unchanged.
    """
    p = Path(local_file)
    return p if p.is_absolute() else atlas_dir() / p
