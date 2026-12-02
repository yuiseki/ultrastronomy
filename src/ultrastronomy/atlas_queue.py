"""Persistent machine-managed queue for ATLAS Forced Photometry jobs.

Prevents duplicate submissions for the same target/parameters, tracks task lifecycle
(queued -> submitting -> submitted -> downloaded -> validated, or failed), and never logs or
persists API tokens.

Job states (`JOB_STATES`):

- `queued`: recorded, nothing sent.
- `submitting`: the job was saved in this state just before the POST to ATLAS. If the process
  stops before a task id is known, the job stays here and `submit_job` refuses it: ATLAS may have
  created a task, and a duplicate task is worse than a delayed one. A person (or an explicit check
  of the ATLAS task list) resolves it with `resolve_submitting`.
- `submitted`: ATLAS returned a task id.
- `downloaded`, `validated`, `failed`.

The queue file is replaced atomically (temp file in the same directory, fsync, `os.replace`), and
writers are serialised with an `fcntl` lock on `<queue>.lock`.

The token is sent only over https to the ATLAS forced-photometry host; every authenticated URL,
including a stored `task_url`, is checked first, and a redirect to any other host is refused.
"""

from __future__ import annotations

import contextlib
import fcntl
import json
import math
import os
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator

from ultrastronomy import data_paths

ATLAS_HOST = "fallingstar-data.com"
ATLAS_PATH_PREFIX = "/forcedphot/"
ATLAS_QUEUE_API = f"https://{ATLAS_HOST}{ATLAS_PATH_PREFIX}queue/"

JOB_STATES = ("queued", "submitting", "submitted", "downloaded", "validated", "failed")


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
    status: str = "queued"  # one of JOB_STATES
    task_id: int | None = None
    task_url: str | None = None
    result_url: str | None = None
    local_file: str | None = None
    sha256: str | None = None
    sha256_recorded_truncated: str | None = None
    sha256_source: str | None = None
    sha256_evidence: str | None = None
    validation_study: str | None = None
    verdict: str | None = None
    submitting_at: str | None = None
    submitted_at: str | None = None
    completed_at: str | None = None
    notes: str = ""
    updated_at: str = field(default_factory=utc_now)


class AtlasJobQueue:
    """Persistent JSON-backed ATLAS Forced Photometry job queue with deduplication."""

    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.lock_path = self.path.with_name(self.path.name + ".lock")
        self._lock_fd: int | None = None
        self._lock_depth = 0
        self.data: dict[str, Any] = {
            "schema_version": 1,
            "updated_at": utc_now(),
            "jobs": [],
        }
        self.reload()

    def reload(self) -> None:
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    @contextlib.contextmanager
    def locked(self) -> Iterator[None]:
        """Hold the queue's exclusive `fcntl` lock (re-entrant within this object)."""
        if self._lock_depth == 0:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o644)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
            except BaseException:
                os.close(fd)
                raise
            self._lock_fd = fd
        self._lock_depth += 1
        try:
            yield
        finally:
            self._lock_depth -= 1
            if self._lock_depth == 0 and self._lock_fd is not None:
                fcntl.flock(self._lock_fd, fcntl.LOCK_UN)
                os.close(self._lock_fd)
                self._lock_fd = None

    def job(self, job_key: str) -> dict[str, Any]:
        for j in self.jobs:
            if j["job_key"] == job_key:
                return j
        raise KeyError(f"No ATLAS job {job_key!r} in {self.path}")

    def local_file_path(self, job_key: str) -> Path | None:
        """The job's downloaded file, resolved against `$ULTRA_ATLAS_DIR` (see `data_paths`)."""
        lf = self.job(job_key).get("local_file")
        return data_paths.resolve_atlas_file(lf) if lf else None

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
        exclude_key: str | None = None,
    ) -> dict[str, Any] | None:
        """Return an existing job matching the same target and request conditions, if any."""
        for j in self.jobs:
            if exclude_key is not None and j.get("job_key") == exclude_key:
                continue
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
        """Replace the queue file atomically: temp file in the same directory, fsync, `os.replace`."""
        text = json.dumps(self.data, indent=2, ensure_ascii=False) + "\n"
        with self.locked():
            fd, tmp = tempfile.mkstemp(prefix=f".{self.path.name}.", suffix=".tmp", dir=self.path.parent)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(text)
                    fh.flush()
                    os.fsync(fh.fileno())
                os.replace(tmp, self.path)
            except BaseException:
                with contextlib.suppress(FileNotFoundError):
                    os.unlink(tmp)
                raise
            dir_fd = os.open(self.path.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)

    def submit_job(
        self,
        job_key: str,
        *,
        submit: Callable[..., dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Send one queued job to ATLAS, recording `submitting` on disk before the request.

        Refuses a job that is not `queued` (in particular one left `submitting` by an earlier
        attempt whose outcome is unknown) and a job that duplicates another one. If the request
        raises before a task id is known, the job is left `submitting` and the error re-raised.
        """
        submit = submit or submit_atlas_task
        with self.locked():
            self.reload()
            j = self.job(job_key)
            status = j.get("status")
            if status == "submitting":
                raise RuntimeError(
                    f"ATLAS job {job_key} is 'submitting' since {j.get('submitting_at')}: an earlier attempt may "
                    "have created a task. Check the ATLAS task list and resolve it with resolve_submitting "
                    "before sending again."
                )
            if status != "queued":
                raise RuntimeError(f"ATLAS job {job_key} has status {status!r}; only 'queued' jobs are sent.")
            dup = self.find_duplicate(
                j["gaia_dr3_id"], float(j["ra_j2000"]), float(j["dec_j2000"]), float(j["mjd_min"]),
                bool(j.get("use_reduced", True)), exclude_key=job_key,
            )
            if dup is not None:
                raise ValueError(
                    f"Duplicate ATLAS request blocked: matches existing job {dup['job_key']} "
                    f"(task_id={dup.get('task_id')}, status={dup.get('status')})"
                )
            j["status"] = "submitting"
            j["submitting_at"] = j["updated_at"] = utc_now()
            self.data["updated_at"] = utc_now()
            self.save()
            ra, dec, mjd_min, use_reduced = float(j["ra_j2000"]), float(j["dec_j2000"]), float(j["mjd_min"]), bool(j.get("use_reduced", True))

        res = submit(ra, dec, mjd_min=mjd_min, use_reduced=use_reduced)  # an exception leaves 'submitting'

        with self.locked():
            self.reload()
            j = self.job(job_key)
            j["task_url"] = res.get("task_url") or j.get("task_url")
            if res.get("task_id") is None:
                j["notes"] = (j.get("notes", "") + " | ATLAS answered without a parsable task id; left 'submitting'.").strip(" |")
                j["updated_at"] = utc_now()
                self.save()
                raise RuntimeError(f"ATLAS answered for {job_key} without a task id; job left 'submitting'.")
            j["status"] = "submitted"
            j["task_id"] = int(res["task_id"])
            j["submitted_at"] = res.get("submitted_at") or utc_now()
            j["updated_at"] = utc_now()
            self.data["updated_at"] = utc_now()
            self.save()
            return dict(j)

    def resolve_submitting(
        self,
        job_key: str,
        *,
        task_id: int | None = None,
        task_url: str | None = None,
        no_task_created: bool = False,
        note: str,
    ) -> None:
        """Resolve a job left `submitting`, from what a person or a check saw on ATLAS.

        Give the `task_id` (and `task_url`) of the task that was created, or `no_task_created=True`
        to return the job to `queued`. `note` records who checked and how.
        """
        if (task_id is None) == (not no_task_created):
            raise ValueError("Give exactly one of task_id or no_task_created=True.")
        with self.locked():
            self.reload()
            j = self.job(job_key)
            if j.get("status") != "submitting":
                raise RuntimeError(f"ATLAS job {job_key} is {j.get('status')!r}, not 'submitting'.")
            if task_id is not None:
                url = task_url or f"{ATLAS_QUEUE_API}{int(task_id)}/"
                _validate_atlas_url(url)
                j.update(status="submitted", task_id=int(task_id), task_url=url)
            else:
                j["status"] = "queued"
            j["notes"] = (j.get("notes", "") + f" | {utc_now()} resolved from 'submitting': {note}").strip(" |")
            j["updated_at"] = utc_now()
            self.data["updated_at"] = utc_now()
            self.save()


def _get_token() -> str:
    token = os.environ.get("FORCEDPHOT_API_TOKEN", "").strip()
    if not token:
        raise RuntimeError("FORCEDPHOT_API_TOKEN is not set in the environment.")
    return token


def _validate_atlas_url(url: str) -> None:
    """Refuse any URL that is not https on the ATLAS forced-photometry host, before a token is attached."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https":
        raise ValueError(f"Refusing to send the ATLAS token over {parts.scheme or 'no scheme'!r}; https only.")
    if (parts.hostname or "").lower() != ATLAS_HOST or parts.username or parts.password or parts.port not in (None, 443):
        raise ValueError(f"Refusing to send the ATLAS token to host {parts.hostname!r}; only {ATLAS_HOST}.")
    if not parts.path.startswith(ATLAS_PATH_PREFIX):
        raise ValueError(f"Refusing to send the ATLAS token to path {parts.path!r}; only under {ATLAS_PATH_PREFIX}.")


class _AtlasOnlyRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only when the new URL is itself a valid ATLAS URL; otherwise refuse it.

    urllib copies every header, Authorization included, onto the redirected request.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        newurl = urllib.parse.urljoin(req.full_url, newurl)
        try:
            _validate_atlas_url(newurl)
        except ValueError as e:
            raise RuntimeError(f"Refused ATLAS redirect (HTTP {code}) to {urllib.parse.urlsplit(newurl).hostname!r}: {e}") from None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def build_atlas_opener(*handlers: urllib.request.BaseHandler) -> urllib.request.OpenerDirector:
    """An opener whose redirects stay on the ATLAS host. Extra handlers (tests) replace defaults."""
    return urllib.request.build_opener(_AtlasOnlyRedirectHandler, *handlers)


def _atlas_request(
    url: str,
    *,
    method: str,
    payload: bytes | None = None,
    opener: urllib.request.OpenerDirector | None = None,
    what: str,
) -> dict[str, Any]:
    _validate_atlas_url(url)
    token = _get_token()
    headers = {"Authorization": f"Token {token}", "Accept": "application/json"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=payload, method=method, headers=headers)
    opener = opener or build_atlas_opener()
    try:
        with opener.open(req, timeout=30) as resp:
            _validate_atlas_url(resp.geturl())
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ATLAS API {what} failed with HTTP {e.code}") from None


def submit_atlas_task(
    ra_deg: float,
    dec_deg: float,
    mjd_min: float = 57200.0,
    use_reduced: bool = True,
    *,
    opener: urllib.request.OpenerDirector | None = None,
) -> dict[str, Any]:
    """Submit a single ATLAS Forced Photometry request using FORCEDPHOT_API_TOKEN from env.

    Never prints or includes the API token in returned dicts or exceptions. Prefer
    `AtlasJobQueue.submit_job`, which records the attempt before sending.
    """
    payload = json.dumps(
        {
            "ra": round(float(ra_deg), 6),
            "dec": round(float(dec_deg), 6),
            "mjd_min": float(mjd_min),
            "use_reduced": bool(use_reduced),
        }
    ).encode("utf-8")
    data = _atlas_request(ATLAS_QUEUE_API, method="POST", payload=payload, opener=opener, what="submit")
    task_url = data.get("url", "")
    # Parse task_id from .../queue/<id>/
    parts = [p for p in task_url.strip("/").split("/") if p]
    task_id = int(parts[-1]) if parts and parts[-1].isdigit() else None
    return {
        "task_id": task_id,
        "task_url": task_url,
        "submitted_at": utc_now(),
    }


def check_atlas_task(task_url: str, *, opener: urllib.request.OpenerDirector | None = None) -> dict[str, Any]:
    """Check status of an existing ATLAS Forced Photometry task URL (validated before the token is sent)."""
    data = _atlas_request(task_url, method="GET", opener=opener, what="status check")
    return {
        "finishtimestamp": data.get("finishtimestamp"),
        "starttimestamp": data.get("starttimestamp"),
        "result_url": data.get("result_url"),
        "error_msg": data.get("error_msg"),
    }
