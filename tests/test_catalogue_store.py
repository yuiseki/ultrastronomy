"""Local store of published variable-star catalogues (CDS bulk files or VizieR full-table export)."""

from __future__ import annotations

import gzip
import io
import json

import pytest

from ultrastronomy import catalogue_store as cs


def _tsv(rows, start=1):
    head = "#\n#Table\tJ_X_1_t:\n\nrecno\tID\tPer\n \t \td\n--------\t----\t----\n"
    body = "".join(f"{start + i}\tS{start + i}\t{p}\n" for i, p in enumerate(rows))
    return (head + body).encode()


class FakeMirror:
    """Serves VizieR-like asu-tsv for a table of `n` rows; recno=a..b ranges."""

    def __init__(self, n, fail_once=False):
        self.n = n
        self.calls = []
        self.fail_once = fail_once

    def __call__(self, req, timeout=None):
        url = req.full_url
        self.calls.append(url)
        if self.fail_once:
            self.fail_once = False
            raise ConnectionResetError("cut")
        a, b = url.split("recno=")[1].split("&")[0].split("..")
        a, b = int(a), min(int(b), self.n)
        rows = [1.5 + i for i in range(a, b + 1)] if a <= b else []
        return _Resp(_tsv(rows, start=a))


class _Resp(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


SPEC = cs.CatalogueSpec(
    id="J/X/1", title="Test catalogue", bibcode="2099X....1....1T", tables=["t"],
    terms="cite the paper and VizieR", mirrors=["https://mirror.example"],
)


def test_parse_asu_tsv_reads_header_units_and_rows():
    cols, units, rows = cs.parse_asu_tsv(_tsv([3.0, 4.0]).decode())
    assert cols == ["recno", "ID", "Per"]
    assert units[2] == "d"
    assert rows == [["1", "S1", "3.0"], ["2", "S2", "4.0"]]


def test_fetch_table_in_chunks_and_records_manifest(tmp_path):
    m = FakeMirror(n=25)
    out = cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=m)
    assert out["n_rows"] == 25 and out["n_chunks"] == 3
    d = tmp_path / "J_X_1" / "t"
    parts = sorted(d.glob("part-*.tsv.gz"))
    assert len(parts) == 3
    with gzip.open(parts[0], "rt") as f:
        assert "S1\t" in f.read()
    recs = [json.loads(x) for x in (tmp_path / "manifest.jsonl").read_text().splitlines()]
    assert {r["file"] for r in recs} >= {p.relative_to(tmp_path).as_posix() for p in parts}
    r0 = recs[0]
    assert r0["route"] == "vizier_export" and r0["source_url"].startswith("https://mirror.example/viz-bin/asu-tsv")
    assert len(r0["sha256"]) == 64 and r0["n_rows"] == 10 and r0["retrieved_at_utc"].endswith("Z")
    assert r0["catalogue"] == "J/X/1" and r0["table"] == "t"


def test_fetch_table_is_idempotent_and_resumes(tmp_path):
    m = FakeMirror(n=25)
    cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=m)
    n_calls = len(m.calls)
    cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=m)
    assert len(m.calls) == n_calls  # nothing fetched again
    # Remove the last chunk: only it is fetched again.
    last = sorted((tmp_path / "J_X_1" / "t").glob("part-*.tsv.gz"))[-1]
    last.unlink()
    cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=m)
    assert len(m.calls) == n_calls + 1


def test_fetch_retries_after_a_network_error(tmp_path):
    m = FakeMirror(n=5, fail_once=True)
    out = cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=m, backoff_sec=0)
    assert out["n_rows"] == 5


def test_a_chunk_with_wrong_row_numbers_is_refused(tmp_path):
    def bad(req, timeout=None):
        return _Resp(_tsv([1.0, 2.0], start=7))  # asked for 1..10, got rows 7, 8

    with pytest.raises(cs.ExportError):
        cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=bad, retries=0)
    assert not list((tmp_path / "J_X_1" / "t").glob("part-*.tsv.gz"))


def test_read_table_returns_all_rows_in_recno_order(tmp_path):
    cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=FakeMirror(n=25))
    cols, rows = cs.read_table("J/X/1", "t", tmp_path)
    assert cols == ["recno", "ID", "Per"]
    assert [int(r[0]) for r in rows] == list(range(1, 26))


def test_spec_registry_holds_the_priority_catalogues():
    ids = {s.id for s in cs.CATALOGUES}
    assert {"J/MNRAS/519/5271", "J/ApJS/249/18", "II/366", "J/AJ/156/241", "J/AJ/170/15"} <= ids
    for s in cs.CATALOGUES:
        assert s.bibcode and s.terms and s.tables


README = """J/X/1   Test    (Someone, 2099)
================================================================================
File Summary:
--------------------------------------------------------------------------------
 FileName      Lrecl  Records   Explanations
--------------------------------------------------------------------------------
ReadMe            80        .   This file
table2.dat       238   781602   ZTF variables catalog
table3.dat       100      123   Suspected
--------------------------------------------------------------------------------

Byte-by-byte Description of file: table2.dat
"""


def test_cds_file_summary_reads_record_counts():
    assert cs.cds_file_summary(README) == {"ReadMe": None, "table2.dat": 781602, "table3.dat": 123}


def test_cds_readme_failure_is_reported_not_raised(tmp_path):
    import urllib.error

    def down(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 404, "gone", {}, None)

    out = cs.fetch_cds_readme(SPEC, tmp_path, urlopen=down)
    assert out["cds_readme"] is False and "404" in out["error"]


def test_fetch_meta_records_the_column_descriptions(tmp_path):
    def srv(req, timeout=None):
        assert "-meta.all" in req.full_url
        return _Resp(b"#Name: J/X/1\n#Column\tPer\t(F10.7)\tPeriod\t[d]\n")

    out = cs.fetch_meta(SPEC, tmp_path, urlopen=srv)
    p = tmp_path / "J_X_1" / "vizier-meta.txt"
    assert p.exists() and out["bytes"] == p.stat().st_size
    assert read_rec(tmp_path, "J_X_1/vizier-meta.txt")["route"] == "vizier_meta"


def test_status_counts_rows_per_table(tmp_path):
    cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=FakeMirror(n=25))
    st = cs.status(tmp_path)
    assert st["J/X/1"]["t"]["n_rows"] == 25 and st["J/X/1"]["t"]["n_chunks"] == 3


def read_rec(root, rel):
    return cs.read_manifest(root)[rel]


def test_iter_rows_streams_chunk_by_chunk(tmp_path):
    cs.fetch_table(SPEC, "t", tmp_path, chunk_rows=10, urlopen=FakeMirror(n=25))
    it = cs.iter_rows("J/X/1", "t", tmp_path)
    cols = next(it)
    assert cols == ["recno", "ID", "Per"]
    rows = list(it)
    assert sorted(int(r[0]) for r in rows) == list(range(1, 26))
