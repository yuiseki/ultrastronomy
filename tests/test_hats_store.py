"""Tests for Priority 2: Local-first HATS shared store helpers."""

from __future__ import annotations

import hashlib
from pathlib import Path

from ultrastronomy import hats_store as HS


def test_healpix_nest_and_partition_lookup(tmp_path):
    # Known mapping verified against ZTF DR24 HATS hierarchy:
    # ra=244.26606, dec=0.70083 -> order 5 npix=7831, order 4 npix=1957 (7831 // 4 == 1957).
    p5 = HS.ang2pix_nest(5, 244.26606, 0.70083)
    p4 = HS.ang2pix_nest(4, 244.26606, 0.70083)
    assert p5 == 7831
    assert p4 == 1957
    assert p5 // 4 == p4

    pcsv = tmp_path / "partition_info.csv"
    pcsv.write_text("Norder,Dir,Npix,num_rows\n5,0,7831,500000\n", encoding="utf-8")
    assert HS.find_partition(pcsv, 244.26606, 0.70083) == (5, 0, 7831)
    assert HS.find_partition(pcsv, 10.0, 10.0) is None


def test_md5_lookup_and_verification(tmp_path):
    f = tmp_path / "part0.snappy.parquet"
    f.write_bytes(b"parquet-bytes")
    digest = hashlib.md5(b"parquet-bytes").hexdigest()
    md5file = tmp_path / "md5sums.txt"
    md5file.write_text(f"{digest}  dataset/Norder=5/Dir=0/Npix=7831/part0.snappy.parquet\n", encoding="utf-8")

    exp = HS.expected_md5(md5file, "dataset/Norder=5/Dir=0/Npix=7831/part0.snappy.parquet")
    assert exp == digest
    assert HS.verify_md5(f, exp) is True
    assert HS.verify_md5(f, "0" * 32) is False
    assert HS.storage_usage_bytes(tmp_path) >= len(b"parquet-bytes")
