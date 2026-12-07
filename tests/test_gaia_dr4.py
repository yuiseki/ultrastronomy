"""Local Gaia DR4 store: regions, resumable verified download, manifest, DuckDB queries."""

from __future__ import annotations

import hashlib
import io
import json
import urllib.error

import pytest

from ultrastronomy import gaia_dr4

duckdb = pytest.importorskip("duckdb")

# HQ-001's DR4 source lies in region 7221 (studies/2026-12-07-gaia-dr4-poc).
HQ001 = 4408556953212027520


def test_pixel_string_is_tile_and_twelve_base4_digits():
    s = gaia_dr4.pixel_string(HQ001)
    assert len(s) == 13
    assert s.startswith("7221")
    assert set(s[1:]) <= set("0123")


def test_pixel_string_uses_letters_for_tiles_ten_and_eleven():
    sid = (11 << 24 | 0) << 35
    assert gaia_dr4.pixel_string(sid) == "B" + "0" * 12


def test_region_of_picks_the_region_that_prefixes_the_pixel():
    assert gaia_dr4.region_of(HQ001, ["722", "7221", "A1322"]) == "7221"
    assert gaia_dr4.region_of(HQ001, ["A1322"]) is None


SIZES = (
    "./data/region=7221/sector_001/EpochPhotometry_7221_001_001.parquet\t10\n"
    "./data/region=7221/sector_001/EpochPhotometry_7221_001_002.parquet\t11\n"
    "./data/region=432/sector_001/EpochPhotometry_432_001_001.parquet\t12\n"
    "./data/region=72210/sector_001/EpochPhotometry_72210_001_001.parquet\t13\n"
    "./data/region=72/sector_001/EpochPhotometry_72_001_001.parquet\t14\n"
)
MD5 = "".join(
    f"{'0' * 31}{i}  {line.split()[0]}\n" for i, line in enumerate(SIZES.splitlines())
)


def _index(tmp_path):
    (tmp_path / "s.txt").write_text(SIZES)
    (tmp_path / "m.txt").write_text(MD5)
    return gaia_dr4.parse_index("Photometry/EpochPhotometry", tmp_path / "s.txt", tmp_path / "m.txt")


def test_parse_index_joins_sizes_and_md5(tmp_path):
    idx = _index(tmp_path)
    assert len(idx) == 5
    e = idx[0]
    assert e.rel == "data/region=7221/sector_001/EpochPhotometry_7221_001_001.parquet"
    assert (e.region, e.bytes, e.md5) == ("7221", 10, "0" * 32)


def test_parse_index_refuses_a_file_without_md5(tmp_path):
    (tmp_path / "s.txt").write_text(SIZES)
    (tmp_path / "m.txt").write_text(MD5.splitlines(keepends=True)[0])
    with pytest.raises(ValueError):
        gaia_dr4.parse_index("P", tmp_path / "s.txt", tmp_path / "m.txt")


def test_files_for_regions_covers_coarser_and_finer_partitions(tmp_path):
    idx = _index(tmp_path)
    got = {e.region for e in gaia_dr4.files_for_regions(idx, ["7221"])}
    # 7221 itself, a finer region inside it, and a coarser region containing it.
    assert got == {"7221", "72210", "72"}


class FakeServer:
    """Serves bytes by URL; honours Range; can cut a response short once."""

    def __init__(self, files):
        self.files = files
        self.calls = []
        self.cut_after = None

    def __call__(self, req, timeout=None):
        url = req.full_url
        rng = req.headers.get("Range")
        self.calls.append((url, rng))
        data = self.files[url]
        start = int(rng.split("=")[1].split("-")[0]) if rng else 0
        body = data[start:]
        if self.cut_after is not None:
            body, self.cut_after = body[: self.cut_after], None
            return _Resp(body, 206 if rng else 200, broken=True)
        return _Resp(body, 206 if rng else 200)


class _Resp(io.BytesIO):
    def __init__(self, body, status, broken=False):
        super().__init__(body)
        self.status = status
        self.broken = broken

    def read(self, n=-1):
        out = super().read(n)
        if self.broken and not out:
            raise ConnectionResetError("cut")
        return out

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def _entry(data, name="EpochPhotometry_7221_001_001.parquet", md5=None):
    return gaia_dr4.FileEntry(
        product="Photometry/EpochPhotometry",
        rel=f"data/region=7221/sector_001/{name}",
        region="7221",
        bytes=len(data),
        md5=md5 or hashlib.md5(data).hexdigest(),
    )


def test_fetch_writes_verifies_and_records(tmp_path):
    data = b"x" * 5000
    e = _entry(data)
    srv = FakeServer({gaia_dr4.url_of(e): data})
    rec = gaia_dr4.fetch_file(e, tmp_path, urlopen=srv)
    path = tmp_path / e.product / e.rel
    assert path.read_bytes() == data
    assert rec["md5_ok"] and rec["sha256"] == hashlib.sha256(data).hexdigest()
    assert rec["source_url"] == gaia_dr4.url_of(e)
    assert not list(tmp_path.rglob("*.part"))
    lines = (tmp_path / "manifest.jsonl").read_text().splitlines()
    assert json.loads(lines[-1])["rel"] == e.rel


def test_fetch_is_idempotent(tmp_path):
    data = b"y" * 100
    e = _entry(data)
    srv = FakeServer({gaia_dr4.url_of(e): data})
    gaia_dr4.fetch_file(e, tmp_path, urlopen=srv)
    rec = gaia_dr4.fetch_file(e, tmp_path, urlopen=srv)
    assert len(srv.calls) == 1
    assert rec["skipped"] is True


def test_fetch_resumes_an_interrupted_download_with_range(tmp_path):
    data = bytes(range(256)) * 40
    e = _entry(data)
    srv = FakeServer({gaia_dr4.url_of(e): data})
    srv.cut_after = 3000
    with pytest.raises(ConnectionResetError):
        gaia_dr4.fetch_file(e, tmp_path, urlopen=srv)
    assert (tmp_path / e.product / (e.rel + ".part")).stat().st_size == 3000
    gaia_dr4.fetch_file(e, tmp_path, urlopen=srv)
    assert srv.calls[-1][1] == "bytes=3000-"
    assert (tmp_path / e.product / e.rel).read_bytes() == data


def test_fetch_rejects_a_checksum_mismatch_and_keeps_nothing(tmp_path):
    data = b"z" * 64
    e = _entry(data, md5="f" * 32)
    srv = FakeServer({gaia_dr4.url_of(e): data})
    with pytest.raises(gaia_dr4.ChecksumError):
        gaia_dr4.fetch_file(e, tmp_path, urlopen=srv)
    assert not (tmp_path / e.product / e.rel).exists()
    assert not (tmp_path / e.product / (e.rel + ".part")).exists()


def test_fetch_refuses_to_pass_the_byte_budget(tmp_path):
    data = b"q" * 100
    e = _entry(data)
    srv = FakeServer({gaia_dr4.url_of(e): data})
    with pytest.raises(gaia_dr4.BudgetError):
        gaia_dr4.fetch_all([e], tmp_path, budget_bytes=50, urlopen=srv)
    assert srv.calls == []


def test_fetch_all_reports_failures_without_stopping(tmp_path):
    good, bad = b"g" * 10, b"b" * 10
    eg = _entry(good, name="EpochPhotometry_7221_001_001.parquet")
    eb = _entry(bad, name="EpochPhotometry_7221_001_002.parquet")

    def opener(req, timeout=None):
        if req.full_url == gaia_dr4.url_of(eb):
            raise urllib.error.HTTPError(req.full_url, 503, "busy", {}, None)
        return _Resp(good, 200)

    out = gaia_dr4.fetch_all([eg, eb], tmp_path, budget_bytes=10**6, urlopen=opener, retries=0)
    assert [r["rel"] for r in out["ok"]] == [eg.rel]
    assert [r["rel"] for r in out["failed"]] == [eb.rel]


# --- queries on a tiny local store laid out like the official one ---------------------------


def _write(con, path, sql):
    path.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"COPY ({sql}) TO '{path}' (FORMAT parquet)")


@pytest.fixture
def store(tmp_path):
    con = duckdb.connect()
    a = HQ001
    b = HQ001 + 1
    far = (5 << 24) << 35  # tile 5, region 5
    # Real layout: one row per transit (schemas.json of the store study), not list columns.
    ep = tmp_path / "Photometry/EpochPhotometry/data/region=7221/sector_001/EpochPhotometry_7221_001_001.parquet"
    _write(con, ep, f"""
        SELECT * FROM (VALUES
          ({a}::BIGINT, 2::BIGINT, 2.0::DOUBLE, 110.0::FLOAT, 1::INT),
          ({b}::BIGINT, 3::BIGINT, 1.5::DOUBLE, 50.0::FLOAT, 1::INT),
          ({a}::BIGINT, 1::BIGINT, 1.0::DOUBLE, 100.0::FLOAT, 1::INT)
        ) t(source_id, transit_id, g_obs_time, g_flux, g_n_obs)""")
    ep2 = tmp_path / "Photometry/EpochPhotometry/data/region=5/sector_001/EpochPhotometry_5_001_001.parquet"
    _write(con, ep2, f"SELECT {far}::BIGINT AS source_id, 1::BIGINT AS transit_id, 9.0::DOUBLE AS g_obs_time, "
                     "1.0::FLOAT AS g_flux, 1::INT AS g_n_obs")
    gs = tmp_path / "GaiaSource/data/region=7221/sector_001/GaiaSource_7221_001_001.parquet"
    _write(con, gs, f"""
        SELECT * FROM (VALUES
          ({a}::BIGINT, 244.123523::DOUBLE, 0.674412::DOUBLE, 16.7::DOUBLE),
          ({b}::BIGINT, 244.124523::DOUBLE, 0.674412::DOUBLE, 18.0::DOUBLE)
        ) t(source_id, ra, dec, phot_g_mean_mag)""")
    return tmp_path


def test_epoch_photometry_gathers_transit_rows_into_lists_ordered_by_transit(store):
    rows = gaia_dr4.epoch_photometry([HQ001, HQ001 + 1], store, columns=["g_obs_time", "g_flux"])
    assert [r["source_id"] for r in rows] == [HQ001, HQ001 + 1]
    one = rows[0]
    assert one["transit_id"] == [1, 2]
    assert one["g_obs_time"] == [1.0, 2.0]
    assert one["g_flux"] == [100.0, 110.0]
    assert rows[1]["g_flux"] == [50.0]


def test_query_by_source_ids_returns_the_rows_as_stored(store):
    rows = gaia_dr4.query_by_source_ids(gaia_dr4.EPOCH, [HQ001], store, columns=["g_flux"])
    assert sorted(r["g_flux"] for r in rows) == [100.0, 110.0]


def test_epoch_photometry_for_an_id_outside_the_store_is_reported(store):
    far_missing = (9 << 24) << 35
    with pytest.raises(gaia_dr4.NotInStore):
        gaia_dr4.epoch_photometry([far_missing], store)


def test_cone_search_returns_sources_with_their_distance(store):
    rows = gaia_dr4.cone(244.123523, 0.674412, 2.0 / 3600, store)
    assert [r["source_id"] for r in rows] == [HQ001]
    assert rows[0]["dist_arcsec"] == pytest.approx(0.0, abs=1e-6)
    rows = gaia_dr4.cone(244.123523, 0.674412, 5.0 / 3600, store)
    assert [r["source_id"] for r in rows] == [HQ001, HQ001 + 1]
    assert rows[1]["dist_arcsec"] == pytest.approx(3.6, abs=0.01)


def test_fetch_all_in_parallel_gets_every_file_and_one_manifest_line_each(tmp_path):
    datas = [bytes([i]) * (100 + i) for i in range(12)]
    entries = [_entry(d, name=f"EpochPhotometry_7221_001_{i:03d}.parquet") for i, d in enumerate(datas)]
    srv = FakeServer({gaia_dr4.url_of(e): d for e, d in zip(entries, datas)})
    out = gaia_dr4.fetch_all(entries, tmp_path, budget_bytes=10**6, urlopen=srv, workers=4)
    assert len(out["ok"]) == 12 and not out["failed"]
    lines = (tmp_path / "manifest.jsonl").read_text().splitlines()
    assert sorted(json.loads(x)["rel"] for x in lines) == sorted(e.rel for e in entries)
    for e, d in zip(entries, datas):
        assert (tmp_path / e.product / e.rel).read_bytes() == d
