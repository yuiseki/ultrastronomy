"""Persistent machine-managed queue for ATLAS Forced Photometry jobs.

Prevents duplicate submissions for the same target/parameters, tracks task lifecycle
(submitted -> downloaded -> validated), and never logs or persists API tokens.
"""

from __future__ import annotations

import json
import math
import os
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ATLAS_QUEUE_API = "https://fallingstar-data.com/forcedphot/queue/"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sep_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    a = math.sin(0.5 * (d2 - d1)) ** 2 + math.cos(d1) * math.cos(d2) * math.sin(0.5 * (r2 - r1)) ** 2
    return math.degrees(2.0 * math.asin(min(1.0, math.sqrt(max(0.0, a))))) * 3600.0


@dataclass
class AtlasJob:
    job_key: str
    gaia_dr3_id: str
    ztf_id: str
    ra_j2000: float
    dec_j2000: float
    mjd_min: float
    use_reduced: bool = True
    plan_path: str = ""
    status: str = "queued"  # queued | submitted | downloaded | validated | failed
    task_id: int | None = None
    task_url: str | None = None
    result_url: str | None = None
    local_file: str | None = None
    sha256: str | None = None
    validation_study: str | None = None
    verdict: str | None = None
    submitted_at: str | None = None
    completed_at: str | None = None
    notes: str = ""
    updated_at: str = field(default_factory=utc_now)


class AtlasJobQueue:
    """Persistent JSON-backed ATLAS Forced Photometry job queue with deduplication."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.data: dict[str, Any] = {
            "schema_version": 1,
            "updated_at": utc_now(),
            "jobs": [],
        }
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    @property
    def jobs(self) -> list[dict[str, Any]]:
        return self.data.get("jobs", [])

    def find_duplicate(
        self,
        gaia_dr3_id: str,
        ra_j2000: float,
        dec_j2000: float,
        mjd_min: float,
        use_reduced: bool = True,
        tol_arcsec: float = 5.0,
    ) -> dict[str, Any] | None:
        """Return an existing job matching the same target and request conditions, if any."""
        for j in self.jobs:
            if bool(j.get("use_reduced", True)) != bool(use_reduced):
                continue
            if abs(float(j.get("mjd_min", 0.0)) - float(mjd_min)) > 1.0:
                continue
            same_id = str(j.get("gaia_dr3_id", "")) == str(gaia_dr3_id) and str(gaia_dr3_id) != ""
            close_pos = _sep_arcsec(ra_j2000, dec_j2000, float(j["ra_j2000"]), float(j["dec_j2000"])) <= tol_arcsec
            if same_id or close_pos:
                return j
        return None

    def upsert_job(self, job: AtlasJob, *, allow_duplicate: bool = False) -> None:
        idx = next((i for i, j in enumerate(self.jobs) if j["job_key"] == job.job_key), None)
        if idx is None and not allow_duplicate:
            dup = self.find_duplicate(job.gaia_dr3_id, job.ra_j2000, job.dec_j2000, job.mjd_min, job.use_reduced)
            if dup is not None:
                raise ValueError(
                    f"Duplicate ATLAS request blocked: matches existing job {dup['job_key']} (task_id={dup.get('task_id')}, status={dup.get('status')})"
                )
        job.updated_at = utc_now()
        d = asdict(job)
        if idx is not None:
            self.data["jobs"][idx] = d
        else:
            self.data["jobs"].append(d)
        self.data["updated_at"] = utc_now()

    def pending_tasks(self) -> list[dict[str, Any]]:
        return [j for j in self.jobs if j.get("status") == "submitted" and j.get("task_id") is not None]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _get_token() -> str:
    token = os.environ.get("FORCEDPHOT_API_TOKEN", "").strip()
    if not token:
        raise RuntimeError("FORCEDPHOT_API_TOKEN is not set in the environment.")
    return token


def submit_atlas_task(ra_deg: float, dec_deg: float, mjd_min: float = 57200.0, use_reduced: bool = True) -> dict[str, Any]:
    """Submit a single ATLAS Forced Photometry request using FORCEDPHOT_API_TOKEN from env.

    Never prints or includes the API token in returned dicts or exceptions.
    """
    token = _get_token()
    payload = json.dumps(
        {
            "ra": round(float(ra_deg), 6),
            "dec": round(float(dec_deg), 6),
            "mjd_min": float(mjd_min),
            "use_reduced": bool(use_reduced),
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        ATLAS_QUEUE_API,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Token {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ATLAS API submit failed with HTTP {e.code}") from None
    task_url = data.get("url", "")
    # Parse task_id from .../queue/<id>/
    parts = [p for p in task_url.strip("/").split("/") if p]
    task_id = int(parts[-1]) if parts and parts[-1].isdigit() else None
    return {
        "task_id": task_id,
        "task_url": task_url,
        "submitted_at": utc_now(),
    }


def check_atlas_task(task_url: str) -> dict[str, Any]:
    """Check status of an existing ATLAS Forced Photometry task URL."""
    token = _get_token()
    req = urllib.request.Request(
        task_url,
        method="GET",
        headers={
            "Authorization": f"Token {token}",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ATLAS API status check failed with HTTP {e.code}") from None
    return {
        "finishtimestamp": data.get("finishtimestamp"),
        "starttimestamp": data.get("starttimestamp"),
        "result_url": data.get("result_url"),
        "error_msg": data.get("error_msg"),
    }
