"""Which further Gaia DR4 regions would add the most positive controls per GB (catalogues only).

Counts, per Gaia DR4 region of the official index, the catalogue entries with an 8-100 d period
that could become controls under yield_survey.py's tiers (Chen+2020, II/366, Christy+2023,
Hattori+2025: not ATLAS alone), and the bytes of the products the evaluation needs there
(EpochPhotometry, GaiaSource, SpuriousSignal, AllSourceFlags). Reads no Gaia data beyond the
official file-size index. Writes evidence/region-yield.json.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from ultrastronomy import gaia_dr4
from ultrastronomy.hats_store import ang2pix_nest
import importlib.util

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("ys", HERE / "yield_survey.py")
ys = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ys)
PRODUCTS = ["Photometry/EpochPhotometry", "GaiaSource", "SpuriousSignal", "All-source/AllSourceFlags"]


def main() -> None:
    root = gaia_dr4.default_root()
    idx = {p: gaia_dr4.load_index(p, root) for p in PRODUCTS}
    regions = sorted({e.region for e in idx["Photometry/EpochPhotometry"]})
    size = defaultdict(int)
    for p, es in idx.items():
        for r in regions:
            pass
        for e in es:
            size[(p, e.region)] += e.bytes

    def gb_of(reg):
        tot = 0
        for p, es in idx.items():
            tot += sum(e.bytes for e in gaia_dr4.files_for_regions(es, [reg]))
        return tot / 1e9

    by_level = defaultdict(list)
    for r in regions:
        by_level[len(r)].append(r)
    n = defaultdict(int)
    for e in ys.entries():
        if e[0] == "heinze2018" or e[4] is None:
            continue
        s = gaia_dr4._pixel_string_of_index(ang2pix_nest(12, e[4] % 360.0, e[5]), 12)
        for L in sorted(by_level):
            if s[:L] in set(by_level[L]):
                n[s[:L]] += 1
                break
    local = set(json.loads((HERE.parents[1] / "studies/2026-12-07-gaia-dr4-local-store/regions.json").read_text())["regions"])
    rows = []
    for r, k in n.items():
        g = gb_of(r)
        rows.append({"region": r, "entries": k, "gb": round(g, 3), "entries_per_gb": round(k / g, 1) if g else None,
                     "local": r in local})
    rows.sort(key=lambda x: -(x["entries_per_gb"] or 0))
    out = {"definition": __doc__, "n_regions_with_entries": len(rows), "regions": rows}
    (HERE / "evidence/region-yield.json").write_text(json.dumps(out, indent=1) + "\n")
    cum_k = cum_g = 0
    for x in rows[:40]:
        if x["local"]:
            continue
        cum_k += x["entries"]; cum_g += x["gb"]
        print(x["region"], x["entries"], x["gb"], x["entries_per_gb"], "cum", cum_k, round(cum_g, 1))


if __name__ == "__main__":
    main()
