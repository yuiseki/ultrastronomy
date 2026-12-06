"""Analyze only the preselected TESSCut sectors using the frozen plan."""
from __future__ import annotations
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from ultrastronomy import data_paths, periods2
from ultrastronomy.independent_validation import amplitude_localization, fit_frequency_amplitudes

ROOT=Path(__file__).parent
RETRIEVAL=ROOT/"evidence"/"retrieval.json"
OUT=ROOT/"evidence"/"analysis.json"
PERIOD_DAYS=5.787146
GAIA_SOURCE_ID="3913188786930520064"

def analyze_sector(sector,path,ra,dec):
    with ZipFile(path) as archive, archive.open(archive.namelist()[0]) as raw, fits.open(raw,memmap=False) as hdus:
        table=hdus[1].data; time=np.asarray(table["TIME"],dtype=float)
        cube=np.asarray(table["FLUX"],dtype=float); quality=np.asarray(table["QUALITY"],dtype=np.int64)
        wcs=WCS(hdus[2].header); px,py=wcs.all_world2pix([[ra,dec]],0)[0]
        ix,iy=int(np.rint(px)),int(np.rint(py))
        ys=slice(max(0,iy-1),min(cube.shape[1],iy+2)); xs=slice(max(0,ix-1),min(cube.shape[2],ix+2))
        aperture=np.nansum(cube[:,ys,xs],axis=(1,2))
        good=(quality==0)&np.isfinite(time)&np.isfinite(aperture)&(aperture>0)
        t=time[good]; mags=-2.5*np.log10(aperture[good]); best=periods2.best_period(t,mags)
        period=None if best is None else float(best["period"])
        rel=None if period is None else min(abs(period/q-1) for q in (PERIOD_DAYS,PERIOD_DAYS/2,PERIOD_DAYS*2))
        image_good=np.isfinite(time)&(quality==0)
        amplitudes=fit_frequency_amplitudes(time[image_good],cube[image_good],1/PERIOD_DAYS)
        loc=amplitude_localization(amplitudes,float(px),float(py))
        center=loc["centroid_distance_px"] is not None and loc["centroid_distance_px"]<=1.5
        ratio=loc["central5x5_to_outer_median_ratio"] is not None and loc["central5x5_to_outer_median_ratio"]>=2
        return {"sector":sector,"time_system":"BTJD days","tstart":float(hdus[1].header["TSTART"]),"tstop":float(hdus[1].header["TSTOP"]),
          "baseline_days":float(np.ptp(t)) if t.size else None,"quality_zero_cadence_count":int(image_good.sum()),
          "valid_positive_aperture_cadence_count":int(good.sum()),"target_pixel_x_zero_based":float(px),"target_pixel_y_zero_based":float(py),
          "period_search":best,"period_relative_match_to_ztf_or_harmonic":rel,
          "period_screen_pass":bool(best is not None and good.sum()>=200 and rel is not None and rel<=.01),
          "spatial_screen":loc|{"centroid_pass":bool(center),"central_to_outer_pass":bool(ratio),"screen_pass":bool(center and ratio)}}

def main():
    if OUT.exists(): raise SystemExit(f"Refusing to overwrite analysis evidence: {OUT}")
    r=json.loads(RETRIEVAL.read_text(encoding="utf-8")); data=data_paths.data_dir(); sectors=[]
    for item in r["cutouts"]:
        if item.get("result")!="saved_outside_git": continue
        sectors.append(analyze_sector(int(item["sector"]),data/item["local_path_relative_to_ultra_data_dir"],float(r["ra_deg"]),float(r["dec_deg"])))
    result={"target":"ZTFDR-524208400004042","gaia_source_id":GAIA_SOURCE_ID,"novelty_assessment":"insufficiently_checked; unrestricted VizieR and literature checks incomplete",
      "fap_interpretation":"periods2 FAP is descriptive; not calibrated for TESS","sectors":sectors,
      "period_screen_pass_all_selected_sectors":bool(sectors) and all(s["period_screen_pass"] for s in sectors),
      "spatial_screen_pass_any_selected_sector":any(s["spatial_screen"]["screen_pass"] for s in sectors),
      "raw_data_paths":[x["local_path_relative_to_ultra_data_dir"] for x in r["cutouts"] if x.get("result")=="saved_outside_git"]}
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("target","gaia_source_id","period_screen_pass_all_selected_sectors","spatial_screen_pass_any_selected_sector","sectors","evidence")}|{"evidence":str(OUT)},ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
