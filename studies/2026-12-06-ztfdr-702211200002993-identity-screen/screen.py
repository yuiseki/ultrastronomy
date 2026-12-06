#!/usr/bin/env python3
"""One-shot bounded VSX, SIMBAD and Gaia metadata screen for p676's second lead."""
from __future__ import annotations
import csv, hashlib, io, json, math, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

RA, DEC = 70.191597, 42.2458267
ZTF_ID = "ZTFDR-702211200002993"
OUT = Path(__file__).parent / "evidence" / "catalogue-screen.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"
MAX_BYTES = 2_000_000

def sep_arcsec(ra: float, dec: float) -> float:
    a,b,c,d=map(math.radians,(RA,DEC,ra,dec))
    x=math.sin((d-b)/2)**2+math.cos(b)*math.cos(d)*math.sin((c-a)/2)**2
    return math.degrees(2*math.asin(math.sqrt(min(1,max(0,x)))))*3600

def get(url: str, timeout: int) -> dict:
    retrieved=datetime.now(timezone.utc).isoformat()
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json,text/csv"})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response:
            body=response.read(MAX_BYTES+1)
            result={"retrieved_at_utc":retrieved,"http_status":response.status,"content_type":response.headers.get("Content-Type"),"response_bytes":len(body)}
            if len(body)>MAX_BYTES:
                result["error"]="response exceeded 2 MB cap"
                return result
            result["response_sha256"]=hashlib.sha256(body).hexdigest()
            return result|{"_body":body.decode("utf-8","replace")}
    except urllib.error.HTTPError as exc:
        body=exc.read(MAX_BYTES+1)
        return {"retrieved_at_utc":retrieved,"http_status":exc.code,"content_type":exc.headers.get("Content-Type"),"response_bytes":len(body),"response_sha256":hashlib.sha256(body).hexdigest(),"error":f"HTTPError {exc.code}"}
    except Exception as exc:
        return {"retrieved_at_utc":retrieved,"http_status":None,"error":f"{type(exc).__name__}: {str(exc)[:240]}"}

def query(url: str, timeout: int, parser) -> dict:
    result=get(url,timeout); body=result.pop("_body",None)
    result["request_sha256"]=hashlib.sha256(url.encode()).hexdigest()
    if body is not None:
        try: result.update(parser(body))
        except Exception as exc: result["parse_error"]=type(exc).__name__
    return result

def main() -> dict:
    if OUT.exists(): raise SystemExit(f"Refusing to repeat one-shot screen: {OUT}")
    out={"target_ztf_id":ZTF_ID,"ra_deg":RA,"dec_deg":DEC,"p676_period_days":{"r":1.584585,"g":1.584512},"one_attempt_per_endpoint":True}
    vsx_url="https://vsx.aavso.org/index.php?"+urllib.parse.urlencode({"view":"api.list","ra":f"{RA:.7f}","dec":f"{DEC:.7f}","radius":f"{60/3600:.7f}","format":"json"})
    def parse_vsx(body):
        payload=json.loads(body); rows=payload.get("VSXObjects",{}).get("VSXObject",[])
        rows=[rows] if isinstance(rows,dict) else rows
        matches=[]
        for row in rows:
            try: matches.append({"name":row.get("Name"),"offset_arcsec":round(sep_arcsec(float(row["RA2000"]),float(row["Declination2000"])),3),"variability_type":row.get("VariabilityType")})
            except Exception: continue
        return {"match_count":len(matches),"matches":matches[:10]}
    out["vsx_60arcsec"]=query(vsx_url,20,parse_vsx)
    adql=("SELECT TOP 50 main_id,ra,dec,otype,bibcode FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
          f"CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    sim_url="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?"+urllib.parse.urlencode({"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"json","QUERY":adql})
    def parse_simbad(body):
        payload=json.loads(body); cols=[m["name"] for m in payload.get("metadata",[])]; rows=[dict(zip(cols,r)) for r in payload.get("data",[])]
        for row in rows:
            try: row["offset_arcsec"]=round(sep_arcsec(float(row["ra"]),float(row["dec"])),3)
            except Exception: pass
        return {"match_count":len(rows),"matches":rows[:10]}
    out["simbad_15arcsec"]=query(sim_url,30,parse_simbad)
    gaia_adql=("SELECT TOP 100 source_id,ra,dec,phot_variable_flag,phot_g_mean_mag,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS("
               f"POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    gaia_url="https://gea.esac.esa.int/tap-server/tap/sync?"+urllib.parse.urlencode({"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":gaia_adql})
    def parse_gaia(body):
        rows=list(csv.DictReader(io.StringIO(body)))
        for row in rows:
            try: row["separation_arcsec"]=round(sep_arcsec(float(row["ra"]),float(row["dec"])),4)
            except Exception: pass
        rows.sort(key=lambda r: float(r.get("separation_arcsec") or 1e9))
        return {"row_count":len(rows),"matches":rows[:30]}
    out["gaia_dr3_15arcsec"]=query(gaia_url,45,parse_gaia)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return out

if __name__=="__main__":
    result=main()
    print(json.dumps({"target":result["target_ztf_id"],"vsx":{k:v for k,v in result["vsx_60arcsec"].items() if k not in {"_body","url"}},"simbad":{k:v for k,v in result["simbad_15arcsec"].items() if k not in {"_body","url"}},"gaia":{"http_status":result["gaia_dr3_15arcsec"].get("http_status"),"row_count":result["gaia_dr3_15arcsec"].get("row_count"),"matches":result["gaia_dr3_15arcsec"].get("matches",[])},"evidence":str(OUT)},ensure_ascii=False,indent=2))
