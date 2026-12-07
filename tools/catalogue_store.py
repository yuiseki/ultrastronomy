"""Fetch and check the local store of published catalogues (`ultrastronomy.catalogue_store`).

    uv run python tools/catalogue_store.py fetch [--catalogue J/ApJS/249/18 ...] [--chunk-rows 200000]
    uv run python tools/catalogue_store.py status [--out FILE]

`fetch` tries the CDS bulk ReadMe first (recorded when served), records the VizieR column
descriptions, then fetches every table by the export route. Resumable; a file already recorded
and verified is not fetched again. Logs go to tmp/catalogue-store/.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ultrastronomy import catalogue_store as cs
from ultrastronomy.data_paths import repo_tmp_dir


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--catalogue", action="append")
    f.add_argument("--chunk-rows", type=int, default=200_000)
    s = sub.add_parser("status")
    s.add_argument("--out")
    a = ap.parse_args(argv)
    logdir = repo_tmp_dir() / "catalogue-store"
    logdir.mkdir(parents=True, exist_ok=True)
    log_f = open(logdir / "fetch.log", "a", encoding="utf-8")

    def log(msg):
        print(msg, flush=True)
        log_f.write(msg + "\n")
        log_f.flush()

    if a.cmd == "fetch":
        specs = [cs.spec(c) for c in a.catalogue] if a.catalogue else cs.CATALOGUES
        failed = []
        for sp in specs:
            log(json.dumps(cs.fetch_cds_readme(sp)))
            try:
                cs.fetch_meta(sp)
                for t in sp.tables:
                    log(json.dumps(cs.fetch_table(sp, t, chunk_rows=a.chunk_rows, log=log)))
            except cs.ExportError as e:
                log(f"FAILED {sp.id}: {e}")
                failed.append(sp.id)
        (logdir / "last-failures.json").write_text(json.dumps(failed) + "\n")
        return 1 if failed else 0
    st = cs.status()
    text = json.dumps({"root": "data_dir()/vizier", "catalogues": st,
                       "specs": {s.id: {"title": s.title, "bibcode": s.bibcode, "tables": s.tables, "terms": s.terms}
                                 for s in cs.CATALOGUES},
                       "credit": cs.VIZIER_CREDIT}, indent=1)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
