#!/usr/bin/env python3
"""Aggregate per-band quality attrition in the p652 cone; never stores IDs."""
from __future__ import annotations
import json, math
from collections import defaultdict
from pathlib import Path
import duckdb
from ultrastronomy import data_paths

PARTITION=[6,20000,28846]
RA0,DEC0,RAD=260.75,-29.0,0.08
UNTIL=61041.0
OUT=Path(__file__).resolve().parent/'evidence'/'aggregate.json'
PQ=data_paths.hats_partition('lc',*PARTITION)

def blank():
 return {'catalogue_rows':0,'finite_non_null_epochs':0,'clean_epochs_before_cutoff':0,'objects_ge_20_clean_epochs':0,'objects_ge_100_clean_epochs':0,'objects_eligible_after_magnitude_cut':0}

def main():
 if not PQ.is_file():raise FileNotFoundError(PQ)
 c=duckdb.connect(':memory:');c.execute("SET threads=2; SET memory_limit='2GB';")
 dra=(RAD+.005)/max(math.cos(math.radians(DEC0)),.1);ddec=RAD+.005
 rel=c.execute(f"""SELECT filterid,objra,objdec,lightcurve.hmjd,lightcurve.mag,lightcurve.magerr,lightcurve.catflags FROM read_parquet('{PQ}') WHERE filterid IN (1,2) AND objra BETWEEN {RA0-dra} AND {RA0+dra} AND objdec BETWEEN {DEC0-ddec} AND {DEC0+ddec}""")
 stats=defaultdict(blank)
 while rows:=rel.fetchmany(64):
  for fid,ra,dec,ts,ms,es,cfs in rows:
   ra,dec=float(ra),float(dec)
   r1,d1,r2,d2=map(math.radians,(RA0,DEC0,ra,dec))
   a=math.sin(.5*(d2-d1))**2+math.cos(d1)*math.cos(d2)*math.sin(.5*(r2-r1))**2
   sep=math.degrees(2*math.asin(min(1,math.sqrt(max(0,a)))))
   rad=RAD+(.003 if int(fid)==1 else 0)
   if sep>rad:continue
   s=stats[str(int(fid))];s['catalogue_rows']+=1;finite=0;clean=[]
   for t,m,e,cf in zip(ts or [],ms or [],es or [],cfs or []):
    if t is None or m is None or e is None:continue
    t,m,e=float(t),float(m),float(e)
    if not all(map(math.isfinite,(t,m,e))):continue
    finite+=1
    if cf is None or int(cf)!=0 or t>=UNTIL:continue
    clean.append(m)
   s['finite_non_null_epochs']+=finite;s['clean_epochs_before_cutoff']+=len(clean)
   if len(clean)>=20:s['objects_ge_20_clean_epochs']+=1
   if len(clean)>=100:
    s['objects_ge_100_clean_epochs']+=1
    if 15.5<=sorted(clean)[len(clean)//2]<=18.2:s['objects_eligible_after_magnitude_cut']+=1
 c.close(); OUT.parent.mkdir(parents=True,exist_ok=True)
 result={'partition':PARTITION,'cone_center_deg':[RA0,DEC0],'r_radius_deg':RAD,'g_radius_deg':RAD+.003,'cutoff_hmjd_exclusive':UNTIL,'magnitude_range_inclusive':[15.5,18.2],'by_filterid':dict(stats),'periods_or_fap_computed':False,'source_ids_written':False}
 OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result['by_filterid'],sort_keys=True))
if __name__=='__main__':main()
