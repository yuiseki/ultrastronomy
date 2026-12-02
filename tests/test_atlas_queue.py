"""Tests for persistent ATLAS Forced Photometry machine queue and deduplication."""

from pathlib import Path
import pytest

from ultrastronomy.atlas_queue import AtlasJob, AtlasJobQueue


def test_atlas_queue_deduplication_and_lifecycle(tmp_path: Path) -> None:
    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)

    j1 = AtlasJob(
        job_key="gaia-4408556953212027520-reduced",
        gaia_dr3_id="4408556953212027520",
        ztf_id="ZTFDR-430213200005392",
        ra_j2000=244.123523,
        dec_j2000=0.674412,
        mjd_min=57200.0,
        use_reduced=True,
        status="validated",
        task_id=5424357,
        task_url="https://fallingstar-data.com/forcedphot/queue/5424357/",
    )
    q.upsert_job(j1)
    q.save()

    q2 = AtlasJobQueue(qpath)
    assert len(q2.jobs) == 1
    assert q2.pending_tasks() == []

    # Duplicate target with different key must be blocked
    dup_job = AtlasJob(
        job_key="duplicate-attempt",
        gaia_dr3_id="4408556953212027520",
        ztf_id="ZTFDR-430213200005392",
        ra_j2000=244.123523,
        dec_j2000=0.674412,
        mjd_min=57200.0,
        use_reduced=True,
    )
    with pytest.raises(ValueError, match="Duplicate ATLAS request blocked"):
        q2.upsert_job(dup_job)

    # Distinct target succeeds and shows in pending_tasks once submitted
    j2 = AtlasJob(
        job_key="gaia-4408609661049194368-reduced",
        gaia_dr3_id="4408609661049194368",
        ztf_id="ZTFDR-430213100003325",
        ra_j2000=245.359139,
        dec_j2000=0.812494,
        mjd_min=57200.0,
        use_reduced=True,
        status="submitted",
        task_id=9999999,
        task_url="https://fallingstar-data.com/forcedphot/queue/9999999/",
    )
    q2.upsert_job(j2)
    assert len(q2.pending_tasks()) == 1
    assert q2.pending_tasks()[0]["task_id"] == 9999999


# --- token only to the ATLAS host over https -------------------------------------------------

import email.message
import io
import json
import os
import urllib.request

from ultrastronomy import atlas_queue as AQ

FAKE_TOKEN = "test-token-not-real"


class FakeHTTPS(urllib.request.HTTPSHandler):
    """Fake transport: records each request and answers from a {url: (code, headers, body)} table."""

    def __init__(self, routes):
        super().__init__()
        self.routes = routes
        self.seen = []

    def https_open(self, req):
        self.seen.append((req.full_url, req.get_header("Authorization")))
        code, hdrs, body = self.routes[req.full_url]
        msg = email.message.Message()
        for k, v in hdrs.items():
            msg[k] = v
        resp = urllib.request.addinfourl(io.BytesIO(body), msg, req.full_url, code)
        resp.msg = "OK" if code == 200 else "Found"
        return resp


class FakeHTTP(urllib.request.HTTPHandler):
    def __init__(self):
        super().__init__()
        self.seen = []

    def http_open(self, req):
        self.seen.append((req.full_url, req.get_header("Authorization")))
        raise AssertionError("plain http must never be opened")


@pytest.fixture
def token(monkeypatch):
    monkeypatch.setenv("FORCEDPHOT_API_TOKEN", FAKE_TOKEN)


TASK = "https://fallingstar-data.com/forcedphot/queue/5425362/"
STATUS_BODY = json.dumps({"finishtimestamp": None, "starttimestamp": "x", "result_url": None, "error_msg": None}).encode()


def test_check_sends_token_to_atlas_host(token):
    fake = FakeHTTPS({TASK: (200, {}, STATUS_BODY)})
    out = AQ.check_atlas_task(TASK, opener=AQ.build_atlas_opener(fake))
    assert out["starttimestamp"] == "x"
    assert fake.seen == [(TASK, f"Token {FAKE_TOKEN}")]


def test_submit_posts_to_atlas_queue(token):
    body = json.dumps({"url": "https://fallingstar-data.com/forcedphot/queue/777/"}).encode()
    fake = FakeHTTPS({AQ.ATLAS_QUEUE_API: (201, {}, body)})
    out = AQ.submit_atlas_task(1.0, 2.0, opener=AQ.build_atlas_opener(fake))
    assert out["task_id"] == 777
    assert fake.seen == [(AQ.ATLAS_QUEUE_API, f"Token {FAKE_TOKEN}")]


@pytest.mark.parametrize(
    "url",
    [
        "http://fallingstar-data.com/forcedphot/queue/5425362/",
        "https://evil.example.com/forcedphot/queue/5425362/",
        "https://fallingstar-data.com.evil.example.com/forcedphot/queue/1/",
        "https://user@fallingstar-data.com/forcedphot/queue/1/",
        "https://fallingstar-data.com:8443/forcedphot/queue/1/",
        "https://fallingstar-data.com/other/1/",
        "fallingstar-data.com/forcedphot/queue/1/",
    ],
)
def test_check_refuses_other_scheme_host_or_path(token, url):
    fake, plain = FakeHTTPS({}), FakeHTTP()
    with pytest.raises(ValueError, match="Refusing"):
        AQ.check_atlas_task(url, opener=AQ.build_atlas_opener(fake, plain))
    assert fake.seen == [] and plain.seen == []


def test_refuses_redirect_off_host(token):
    off = "https://elsewhere.example.org/collect"
    fake = FakeHTTPS({TASK: (302, {"Location": off}, b""), off: (200, {}, STATUS_BODY)})
    with pytest.raises(RuntimeError, match="Refused ATLAS redirect"):
        AQ.check_atlas_task(TASK, opener=AQ.build_atlas_opener(fake))
    assert [u for u, _ in fake.seen] == [TASK]  # the other host is never contacted


def test_refuses_redirect_to_http(token):
    down = "http://fallingstar-data.com/forcedphot/queue/5425362/"
    fake, plain = FakeHTTPS({TASK: (301, {"Location": down}, b"")}), FakeHTTP()
    with pytest.raises(RuntimeError, match="Refused ATLAS redirect"):
        AQ.check_atlas_task(TASK, opener=AQ.build_atlas_opener(fake, plain))
    assert plain.seen == []


def test_follows_redirect_on_atlas_host(token):
    moved = "https://fallingstar-data.com/forcedphot/queue/5425362/?format=json"
    fake = FakeHTTPS({TASK: (302, {"Location": moved}, b""), moved: (200, {}, STATUS_BODY)})
    assert AQ.check_atlas_task(TASK, opener=AQ.build_atlas_opener(fake))["starttimestamp"] == "x"
    assert [u for u, _ in fake.seen] == [TASK, moved]


def test_default_opener_refuses_off_host_redirect():
    handler = next(h for h in AQ.build_atlas_opener().handlers if isinstance(h, urllib.request.HTTPRedirectHandler))
    assert isinstance(handler, AQ._AtlasOnlyRedirectHandler)


# --- atomic save, lock, no second POST ---------------------------------------------------------


def _queued(key="gaia-1-reduced", gaia="1", ra=10.0, dec=20.0):
    return AtlasJob(job_key=key, gaia_dr3_id=gaia, ztf_id="ZTFDR-1", ra_j2000=ra, dec_j2000=dec, mjd_min=57200.0)


def test_interrupted_save_leaves_previous_file(tmp_path, monkeypatch):
    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)
    q.upsert_job(_queued())
    q.save()
    before = qpath.read_bytes()

    q.upsert_job(_queued("gaia-2-reduced", "2", 50.0, -10.0))

    def crash(fd):
        raise OSError("simulated power loss before rename")

    monkeypatch.setattr(AQ.os, "fsync", crash)
    with pytest.raises(OSError, match="simulated"):
        q.save()
    assert qpath.read_bytes() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == ["atlas-job-queue.json", "atlas-job-queue.json.lock"]


def test_save_is_complete_json_and_uses_replace(tmp_path, monkeypatch):
    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)
    q.upsert_job(_queued())
    calls = []
    real_replace = os.replace
    monkeypatch.setattr(AQ.os, "replace", lambda a, b: (calls.append((a, b)), real_replace(a, b)))
    q.save()
    assert len(calls) == 1 and str(calls[0][1]) == str(qpath) and os.path.dirname(calls[0][0]) == str(tmp_path)
    assert json.loads(qpath.read_text())["jobs"][0]["job_key"] == "gaia-1-reduced"


def test_lock_serialises_writers(tmp_path):
    import fcntl

    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)
    with q.locked():
        fd = os.open(q.lock_path, os.O_RDWR)
        try:
            with pytest.raises(BlockingIOError):
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            os.close(fd)
    fd = os.open(q.lock_path, os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)  # free again
    finally:
        os.close(fd)


def test_submit_records_submitting_before_post_and_submitted_after(tmp_path):
    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)
    q.upsert_job(_queued())
    q.save()
    seen_on_disk = []

    def fake_submit(ra, dec, mjd_min, use_reduced):
        seen_on_disk.append(json.loads(qpath.read_text())["jobs"][0]["status"])
        return {"task_id": 4242, "task_url": "https://fallingstar-data.com/forcedphot/queue/4242/", "submitted_at": "t"}

    out = q.submit_job("gaia-1-reduced", submit=fake_submit)
    assert seen_on_disk == ["submitting"]
    assert out["status"] == "submitted" and out["task_id"] == 4242
    assert AtlasJobQueue(qpath).job("gaia-1-reduced")["status"] == "submitted"


def test_crash_between_submit_and_response_blocks_second_post(tmp_path):
    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)
    q.upsert_job(_queued())
    q.save()
    posts = []

    def lost_response(ra, dec, mjd_min, use_reduced):
        posts.append((ra, dec))
        raise TimeoutError("connection dropped after the request was sent")

    with pytest.raises(TimeoutError):
        q.submit_job("gaia-1-reduced", submit=lost_response)
    assert AtlasJobQueue(qpath).job("gaia-1-reduced")["status"] == "submitting"

    # A new process (fresh queue object) must not send it again.
    def must_not_post(*a, **k):
        posts.append(a)
        return {"task_id": 1, "task_url": "x"}

    with pytest.raises(RuntimeError, match="submitting"):
        AtlasJobQueue(qpath).submit_job("gaia-1-reduced", submit=must_not_post)
    assert len(posts) == 1

    # Duplicate detection also sees the 'submitting' job.
    with pytest.raises(ValueError, match="Duplicate ATLAS request blocked"):
        AtlasJobQueue(qpath).upsert_job(_queued("another-key", "1"))

    # A person resolves it explicitly.
    q3 = AtlasJobQueue(qpath)
    q3.resolve_submitting("gaia-1-reduced", task_id=5555, note="task 5555 seen in the ATLAS task list")
    j = AtlasJobQueue(qpath).job("gaia-1-reduced")
    assert j["status"] == "submitted" and j["task_id"] == 5555
    assert j["task_url"] == "https://fallingstar-data.com/forcedphot/queue/5555/"


def test_resolve_no_task_returns_to_queued(tmp_path):
    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)
    q.upsert_job(_queued())
    q.save()
    with pytest.raises(TimeoutError):
        q.submit_job("gaia-1-reduced", submit=lambda *a, **k: (_ for _ in ()).throw(TimeoutError()))
    with pytest.raises(ValueError):
        q.resolve_submitting("gaia-1-reduced", note="ambiguous")
    q.resolve_submitting("gaia-1-reduced", no_task_created=True, note="no task in ATLAS list")
    assert AtlasJobQueue(qpath).job("gaia-1-reduced")["status"] == "queued"


def test_submit_job_refuses_duplicate_of_other_job(tmp_path):
    qpath = tmp_path / "atlas-job-queue.json"
    q = AtlasJobQueue(qpath)
    q.upsert_job(_queued())
    q.upsert_job(_queued("near-dup", "999", 10.0, 20.0001), allow_duplicate=True)
    q.save()
    with pytest.raises(ValueError, match="Duplicate ATLAS request blocked"):
        q.submit_job("near-dup", submit=lambda *a, **k: pytest.fail("must not POST"))
    assert AtlasJobQueue(qpath).job("near-dup")["status"] == "queued"


def test_submitting_is_a_documented_state():
    assert "submitting" in AQ.JOB_STATES
    assert "`submitting`" in AQ.__doc__


def test_queue_local_files_are_relative_and_resolve(monkeypatch, tmp_path):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.setenv("ULTRA_ATLAS_DIR", str(tmp_path))
    q = AtlasJobQueue(root / "studies" / "atlas-job-queue.json")
    for j in q.jobs:
        lf = j.get("local_file")
        if lf:
            assert not os.path.isabs(lf) and "/" not in lf, lf
            assert q.local_file_path(j["job_key"]) == tmp_path / lf


def test_queue_hashes_are_full_sha256():
    root = Path(__file__).resolve().parents[1]
    for j in AtlasJobQueue(root / "studies" / "atlas-job-queue.json").jobs:
        if j.get("sha256"):
            assert len(j["sha256"]) == 64 and int(j["sha256"], 16) >= 0, j["job_key"]
            if j.get("sha256_recorded_truncated"):
                assert j["sha256"].startswith(j["sha256_recorded_truncated"])
