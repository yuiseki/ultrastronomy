"""Run the preregistered single fixed-phase sensitivity injection."""
from __future__ import annotations
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from ultrastronomy import data_paths, periods2
from ultrastronomy.hats_store import query_by_id_lc
from ultrastronomy.independent_validation import inject_sinusoid_after_linear_detrend

ROOT=Path(__file__).parent
ANALYSIS=ROOT/"evidence"/"analysis.json"
RETRIEVAL=ROOT/"evidence"/"retrieval.json"
OUT=ROOT/"evidence"/"injection.json"
OBJECT_ID=524208400004042
PERIOD_DAYS=5.787146
PHASE_RADIANS=0.37
GAIA_RA,GAIA_DEC=177.01401539414914,10.41669041423491

def main():
    if OUT.exists(): raise SystemExit(f"Refusing to overwrite injection evidence: {OUT}")
    analysis=json.loads(ANALYSIS.read_text(encoding="utf-8"))
    if all(x["period_screen_pass"] for x in analysis["sectors"]): raise SystemExit("Conditional injection not required")
    part=data_paths.hats_partition("lc",5,0,6951)
    row=query_by_id_lc(part,[OBJECT_ID],until_hmjd=61041,catflags_mask=(1<<63)-1).get(OBJECT_ID)
    if not row or row["filterid"]!=2: raise SystemExit("Pre-registered clean HATS r series unavailable")
    ztf=np.asarray(row["rows"],dtype=float); t_ztf,mag_ztf,_=ztf.T
    x=t_ztf-t_ztf.mean(); omega=2*np.pi/PERIOD_DAYS
    design=np.column_stack((np.ones(len(x)),x,np.sin(omega*x),np.cos(omega*x)))
    coef=np.linalg.lstsq(design,mag_ztf,rcond=None)[0]
    amplitude=float(np.hypot(coef[2],coef[3]))
    retrieval=json.loads(RETRIEVAL.read_text(encoding="utf-8")); data=data_paths.data_dir(); results=[]
    for sector_result in analysis["sectors"]:
        sector=int(sector_result["sector"])
        if sector_result["period_screen_pass"]: continue
        item=next(x for x in retrieval["cutouts"] if int(x["sector"])==sector)
        path=data/item["local_path_relative_to_ultra_data_dir"]
        with ZipFile(path) as archive, archive.open(archive.namelist()[0]) as raw, fits.open(raw,memmap=False) as hdus:
            table=hdus[1].data; time=np.asarray(table["TIME"],dtype=float)
            cube=np.asarray(table["FLUX"],dtype=float); quality=np.asarray(table["QUALITY"],dtype=np.int64)
            px,py=WCS(hdus[2].header).all_world2pix([[GAIA_RA,GAIA_DEC]],0)[0]
            ix,iy=int(np.rint(px)),int(np.rint(py)); aperture=np.nansum(cube[:,iy-1:iy+2,ix-1:ix+2],axis=(1,2))
            good=(quality==0)&np.isfinite(time)&np.isfinite(aperture)&(aperture>0)
            t=time[good]; mags=-2.5*np.log10(aperture[good])
            injected=inject_sinusoid_after_linear_detrend(t,mags,PERIOD_DAYS,amplitude,PHASE_RADIANS)
            best=periods2.best_period(t,injected); period=None if best is None else float(best["period"])
            relative=None if period is None else min(abs(period/q-1) for q in (PERIOD_DAYS,PERIOD_DAYS/2,PERIOD_DAYS*2))
            results.append({"sector":sector,"valid_cadences":int(good.sum()),"recovered_period_search":best,
              "recovered_relative_match":relative,"recovered_within_one_percent":bool(relative is not None and relative<=.01),
              "injected_semi_amplitude_mag":amplitude})
    result={"target":"ZTFDR-524208400004042","hats_partition":[5,0,6951],"clean_r_epochs":int(len(ztf)),
      "ztf_fixed_period_days":PERIOD_DAYS,"hats_r_fixed_period_semi_amplitude_mag":amplitude,
      "fixed_phase_radians":PHASE_RADIANS,"single_phase_only":True,"no_tess_pixel_dilution_applied":True,
      "period_algorithm":"ultrastronomy.periods2.best_period unchanged","sectors":results,
      "interpretation":"A recovered injection would show algorithmic sensitivity only at this undiluted amplitude and phase. A failed single-phase injection is inconclusive and does not refute the ZTF signal."}
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
