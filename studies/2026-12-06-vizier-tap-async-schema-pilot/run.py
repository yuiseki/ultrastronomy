"""Run one bounded TAPVizieR UWS metadata-only capability check."""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENDPOINT = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/async"
QUERY = "SELECT COUNT(*) FROM TAP_SCHEMA.tables"
CAP = 64 * 1024
TOTAL_LIMIT = 75.0


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect())


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def request(url: str, *, data: bytes | None = None, method: str | None = None, timeout: float = 10.0):
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"User-Agent": "ultrastronomy-tap-async-pilot/1.0"},
    )
    try:
        response = OPENER.open(req, timeout=timeout)
        with response:
            return response.status, dict(response.headers), response.read(CAP + 1)
    except urllib.error.HTTPError as exc:
        with exc:
            return exc.code, dict(exc.headers), exc.read(CAP + 1)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def main() -> None:
    started_at = utc_now()
    started = time.monotonic()
    params = {
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "votable",
        "MAXREC": "10",
        "QUERY": QUERY,
    }
    payload = urllib.parse.urlencode(params).encode("ascii")
    result: dict[str, object] = {
        "endpoint_path": "/TAPVizieR/tap/async",
        "request_utc": started_at,
        "adql_sha256": hashlib.sha256(QUERY.encode("ascii")).hexdigest(),
        "request_budget": {"max_job_creates": 1, "max_phase_polls": 15, "max_result_bytes": CAP, "total_seconds": TOTAL_LIMIT},
        "create_status": None,
        "job_reference_sha256": None,
        "phase": None,
        "poll_count": 0,
        "result_status": None,
        "result_bytes": 0,
        "result_sha256": None,
        "result_eof_under_cap": False,
        "query_status": None,
        "parsed_row_count": None,
        "cleanup_status": None,
        "cleanup_success": False,
        "error_class": None,
    }
    job_url: str | None = None
    try:
        status, headers, body = request(ENDPOINT, data=payload, method="POST", timeout=10.0)
        result["create_status"] = status
        location = headers.get("Location") or headers.get("location")
        if status not in (200, 201, 303) or not location:
            raise RuntimeError(f"job creation did not return a UWS Location (HTTP {status})")
        job_url = urllib.parse.urljoin(ENDPOINT + "/", location)
        result["job_reference_sha256"] = hashlib.sha256(job_url.encode("utf-8")).hexdigest()

        for poll_index in range(15):
            if time.monotonic() - started >= TOTAL_LIMIT:
                raise TimeoutError("overall time budget reached while polling")
            phase_status, _, phase_body = request(job_url.rstrip("/") + "/phase", timeout=6.0)
            result["poll_count"] = poll_index + 1
            if phase_status != 200 or len(phase_body) > CAP:
                raise RuntimeError(f"phase request failed (HTTP {phase_status})")
            phase = phase_body.decode("ascii", errors="replace").strip().upper()
            result["phase"] = phase
            if phase == "COMPLETED":
                break
            if phase in {"ERROR", "ABORTED", "UNKNOWN"}:
                raise RuntimeError(f"job entered terminal phase {phase}")
            time.sleep(3.0)
        else:
            raise TimeoutError("job did not complete within 15 phase polls")

        result_status, _, result_body = request(job_url.rstrip("/") + "/results/result", timeout=10.0)
        result["result_status"] = result_status
        result["result_bytes"] = min(len(result_body), CAP)
        result["result_eof_under_cap"] = len(result_body) <= CAP
        if result_status != 200 or len(result_body) > CAP:
            raise RuntimeError(f"result was not a bounded HTTP 200 (HTTP {result_status})")
        result["result_sha256"] = hashlib.sha256(result_body).hexdigest()
        root = ET.fromstring(result_body)
        infos = [element for element in root.iter() if local_name(element.tag) == "INFO"]
        query_states = [element.attrib.get("value", "").upper() for element in infos if element.attrib.get("name", "").upper() == "QUERY_STATUS"]
        result["query_status"] = query_states[-1] if query_states else None
        fields = [element for element in root.iter() if local_name(element.tag) == "FIELD"]
        rows = [element for element in root.iter() if local_name(element.tag) == "TR"]
        cells = [element for element in rows[0].iter() if local_name(element.tag) == "TD"] if rows else []
        result["parsed_row_count"] = len(rows)
        if result["query_status"] != "OK" or len(rows) != 1 or len(cells) != 1 or not fields:
            raise RuntimeError("VOTable did not contain the planned single successful count row")
        count = int(cells[0].text or "")
        if count < 0:
            raise RuntimeError("catalogue-table count was negative")
        result["catalogue_table_count"] = count
    except Exception as exc:  # record a class only; do not retain service error text
        result["error_class"] = type(exc).__name__
    finally:
        if job_url:
            try:
                cleanup_status, _, _ = request(job_url, method="DELETE", timeout=5.0)
                result["cleanup_status"] = cleanup_status
                result["cleanup_success"] = cleanup_status == 303
            except Exception as exc:
                result["cleanup_status"] = None
                result["cleanup_success"] = False
                result["cleanup_error_class"] = type(exc).__name__

    result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    result["completed_at_utc"] = utc_now()
    result["pilot_success"] = (
        result["phase"] == "COMPLETED"
        and result["result_status"] == 200
        and result["result_eof_under_cap"] is True
        and result["query_status"] == "OK"
        and result.get("catalogue_table_count") is not None
        and result["cleanup_success"] is True
    )
    output = ROOT / "studies/2026-12-06-vizier-tap-async-schema-pilot/evidence/attempt.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
