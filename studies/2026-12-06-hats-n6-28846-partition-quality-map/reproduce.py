#!/usr/bin/env python3
"""Aggregate per-position frozen-selection quality counts in one HATS partition."""
from __future__ import annotations
import json,math
from collections import defaultdict
from pathlib import Path
import duckdb
from ultrastronomy import data_paths

PARTITION=[6,20000,28846]
UNTIL=61041.0
BIN=0.2
OUT=Path(__file__).resolve().parent/'evidence'/'aggregate.json'
PQ=data_paths.hats_partition('lc',*PARTITION)

def blank():
 return {'catalogue_rows':0,'finite_non_null_epochs':0,'clean_epochs_before_cutoff':0,'objects_ge_20_clean_epochs':0,'objects_ge_100_clean_epochs':0,'objects_eligible_after_magnitude_cut':0}

def main():
 if not PQ.is_file():raise FileNotFoundError(PQ)
 con=duckdb.connect(':memory:');con.execute("SET threads=2; SET memory_limit='2GB';")
 rel=con.execute(f"SELECT objra,objdec,lightcurve.hmjd,lightcurve.mag,lightcurve.magerr,lightcurve.catflags FROM read_parquet('{PQ}') WHERE filterid=2")
 bins=defaultdict(blank);total=blank()
 while rows:=rel.fetchmany(64):
  for ra,dec,ts,ms,es,cfs in rows:
   ra,dec=float(ra),float(dec);key=(math.floor(ra/BIN)*BIN,math.floor(dec/BIN)*BIN)
   b=bins[key];b['catalogue_rows']+=1;total['catalogue_rows']+=1
   finite=0;clean=[]
   for t,m,e,cf in zip(ts or [],ms or [],es or [],cfs or []):
    if t is None or m is None or e is None:continue
    t,m,e=float(t),float(m),float(e)
    if not all(map(math.isfinite,(t,m,e))):continue
    finite+=1
    if cf is None or int(cf)!=0 or t>=UNTIL:continue
    clean.append(m)
   n=len(clean);b['finite_non_null_epochs']+=finite;total['finite_non_null_epochs']+=finite
   b['clean_epochs_before_cutoff']+=n;total['clean_epochs_before_cutoff']+=n
   if n>=20:b['objects_ge_20_clean_epochs']+=1;total['objects_ge_20_clean_epochs']+=1
   if n>=100:
    b['objects_ge_100_clean_epochs']+=1;total['objects_ge_100_clean_epochs']+=1
    if 15.5<=sorted(clean)[n//2]<=18.2:b['objects_eligible_after_magnitude_cut']+=1;total['objects_eligible_after_magnitude_cut']+=1
 con.close();OUT.parent.mkdir(parents=True,exist_ok=True)
 result={'partition':PARTITION,'filterid':2,'cutoff_hmjd_exclusive':UNTIL,'magnitude_range_inclusive':[15.5,18.2],'bin_width_deg':BIN,'aggregate_totals':total,'bins':[{'ra_bin_deg':ra,'dec_bin_deg':dec,**v} for (ra,dec),v in sorted(bins.items())],'periods_or_fap_computed':False,'source_ids_written':False}
 OUT.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(total,sort_keys=True))
if __name__=='__main__':main()
