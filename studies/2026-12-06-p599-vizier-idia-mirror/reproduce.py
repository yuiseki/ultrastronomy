from __future__ import annotations

import hashlib
import json
import signal
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = Path(__file__).resolve().parent / "evidence" / "vizier-mirror-check.json"
ENDPOINT = "https://vizier.idia.ac.za/viz-bin/votable"
PARAMS = {
    "-c": "145.1585388+68.5988312",
    "-c.rs": "5.0",
    "-out.max": "3",
    "-out.add": "_r",
}
MAX_BYTES = 128 * 1024 * 1024
TIMEOUT_SECONDS = 120


def _raise_timeout(_signum: int, _frame: object) -> None:
    raise TimeoutError("wall-clock request budget exceeded")


def main() -> int:
    sys.path.insert(0, str(ROOT / "src"))
    from ultrastronomy.vizier_response import votable_query_complete

    url = f"{ENDPOINT}?{urllib.parse.urlencode(PARAMS)}"
    record: dict[str, object] = {
        "endpoint": ENDPOINT,
        "query_parameters": PARAMS,
        "timeout_seconds": TIMEOUT_SECONDS,
        "maximum_response_bytes": MAX_BYTES,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "http_status": None,
        "response_bytes": 0,
        "response_sha256": None,
        "votable_valid": False,
        "query_status_values": [],
        "complete": False,
        "error_kind": None,
    }
    request = urllib.request.Request(url, headers={"User-Agent": "ultrastronomy/1"})
    started = time.monotonic()
    previous_handler = signal.signal(signal.SIGALRM, _raise_timeout)
    signal.setitimer(signal.ITIMER_REAL, TIMEOUT_SECONDS)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            record["http_status"] = response.status
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                record["error_kind"] = "response_exceeds_size_limit"
            else:
                record["response_bytes"] = len(body)
                record["response_sha256"] = hashlib.sha256(body).hexdigest()
                root = ET.fromstring(body)
                if root.tag.rsplit("}", 1)[-1].upper() == "VOTABLE":
                    record["votable_valid"] = True
                    statuses = [
                        element.attrib.get("value", "").strip().upper()
                        for element in root.iter()
                        if element.tag.rsplit("}", 1)[-1].upper() == "INFO"
                        and element.attrib.get("name", "").upper() == "QUERY_STATUS"
                    ]
                    record["query_status_values"] = statuses
                    record["complete"] = votable_query_complete(root)
                else:
                    record["error_kind"] = "not_a_votable"
    except urllib.error.HTTPError as error:
        record["http_status"] = error.code
        record["error_kind"] = "http_error"
    except ET.ParseError:
        record["error_kind"] = "votable_parse_error"
    except TimeoutError:
        record["error_kind"] = "timeout"
    except Exception as error:  # noqa: BLE001
        record["error_kind"] = type(error).__name__
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        record["elapsed_seconds"] = round(time.monotonic() - started, 3)

    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "query_parameters"}))
    return 0 if record["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
