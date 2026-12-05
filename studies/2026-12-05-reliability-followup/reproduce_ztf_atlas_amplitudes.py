#!/usr/bin/env python3
"""Targeted local ZTF amplitude comparison for the two completed ATLAS plans."""
import json, math, os
from pathlib import Path
import duckdb
import numpy as np
from ultrastronomy import data_paths

TARGETS = {
    598208400012345: {"gaia_dr3": "2829307099195717504", "period_d": 48.764953},
    598204100004979: {"gaia_dr3": "2828937044813337216", "period_d": 1.623919},
}
path = data_paths.hats_partition("lc", 5, 0, 5025)
con = duckdb.connect(":memory:")
con.execute("SET threads=4; SET memory_limit='4GB'")
ids = ",".join(map(str, TARGETS))
rows = con.execute(f"""
SELECT objectid, unnest(lightcurve.hmjd) AS hmjd, unnest(lightcurve.mag) AS mag,
       unnest(lightcurve.magerr) AS magerr, unnest(lightcurve.catflags) AS catflags
FROM read_parquet('{path}')
WHERE filterid=2 AND objectid IN ({ids})
""").fetchall()
result = {"dataset":"ZTF DR24 HATS", "partition_relative_path":"lc/dataset/Norder=5/Dir=0/Npix=5025/part0.snappy.parquet",
          "selection":"filterid=2, catflags=0, hmjd<61041, same object IDs as pre-registered ATLAS plans",
          "targets":{}}
for oid, meta in TARGETS.items():
    good=sorted((float(t),float(m),float(e)) for x,t,m,e,c in rows if x==oid and c==0 and t<61041 and math.isfinite(t) and math.isfinite(m) and math.isfinite(e) and e>0)
    t=np.array([r[0] for r in good]); m=np.array([r[1] for r in good]); e=np.array([r[2] for r in good])
    p=meta['period_d']
    out={"gaia_dr3":meta['gaia_dr3'],"ztf_objectid":oid,"period_d":p,"n_clean_r":int(len(m)),
         "median_mag":float(np.median(m)) if len(m) else None,
         "p05_mag":float(np.percentile(m,5)) if len(m) else None,
         "p95_mag":float(np.percentile(m,95)) if len(m) else None,
         "p95_minus_p05_mag":float(np.percentile(m,95)-np.percentile(m,5)) if len(m) else None,
         "max_minus_min_mag":float(np.max(m)-np.min(m)) if len(m) else None}
    if len(m)>=20:
      w=1/np.maximum(e,.001)**2
      X=[np.ones_like(t)]
      for k in (1,2):
        a=2*np.pi*k*t/p; X.extend([np.cos(a),np.sin(a)])
      X=np.column_stack(X); beta=np.linalg.lstsq(X*w[:,None]**.5,m*w**.5,rcond=None)[0]
      phase=np.linspace(0,1,2000,endpoint=False); model=np.zeros_like(phase)+beta[0]
      for k in (1,2): model+=beta[2*k-1]*np.cos(2*np.pi*k*phase)+beta[2*k]*np.sin(2*np.pi*k*phase)
      out['weighted_two_harmonic_amplitude_at_period_mag']=float(np.ptp(model))
    result['targets'][str(oid)]=out
root = Path(__file__).resolve().parents[2]
for oid, meta in TARGETS.items():
    study = root / "studies" / f"2026-12-05-gaia-{meta['gaia_dr3']}-atlas-validation"
    target_result = {
        "reproduction_script": "studies/2026-12-05-reliability-followup/reproduce_ztf_atlas_amplitudes.py",
        **result,
        "targets": {str(oid): result["targets"][str(oid)]},
    }
    (study / "evidence" / "ztf-reference-amplitude.json").write_text(
        json.dumps(target_result, indent=2) + "\n", encoding="utf-8"
    )
print(json.dumps(result,indent=2))
