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
