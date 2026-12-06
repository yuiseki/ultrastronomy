"""One-shot bounded metadata screen for the p670 ZTF survivor."""
from __future__ import annotations
import csv, hashlib, io, json, math, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

RA, DEC = 177.0140076, 10.4166985
OUT = Path(__file__).parent / "evidence" / "catalogue-screen.json"
UA = "ultrastronomy-research/1.0 (https://github.com/yuiseki/ultrastronomy)"

def sep_arcsec(ra: float, dec: float) -> float:
    a,b,c,d=map(math.radians,(RA,DEC,ra,dec))
    x=math.sin((d-b)/2)**2+math.cos(b)*math.cos(d)*math.sin((c-a)/2)**2
    return math.degrees(2*math.asin(math.sqrt(min(1,max(0,x)))))*3600

def get(url: str, timeout: int) -> dict:
    retrieved=datetime.now(timezone.utc).isoformat()
    req=urllib.request.Request(url,headers={"User-Agent":UA})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response:
            body=response.read(2_000_001)
            if len(body)>2_000_000:
                return {"retrieved_at_utc":retrieved,"http_status":response.status,"error":"response exceeded 2 MB cap"}
            return {"retrieved_at_utc":retrieved,"http_status":response.status,
                    "response_sha256":hashlib.sha256(body).hexdigest(),"body":body.decode("utf-8","replace")}
    except urllib.error.HTTPError as exc:
        body=exc.read(2_000_001)
        return {"retrieved_at_utc":retrieved,"http_status":exc.code,
                "response_sha256":hashlib.sha256(body).hexdigest(),"error":f"HTTPError {exc.code}"}
    except Exception as exc:
        return {"retrieved_at_utc":retrieved,"http_status":None,"error":f"{type(exc).__name__}: {str(exc)[:240]}"}

def summarize(name,url,timeout,parser):
    response=get(url,timeout); body=response.pop("body",None)
    response["request_sha256"]=hashlib.sha256(url.encode()).hexdigest()
    if body is not None:
        try: response.update(parser(body))
        except Exception as exc: response["parse_error"]=type(exc).__name__
    return response

def run():
    result={"target":"ZTFDR-524208400004042","ra_deg":RA,"dec_deg":DEC,
            "ztf_period_days":{"r":5.787146,"g":5.782324},"one_attempt_per_endpoint":True}
    vsx_url="https://vsx.aavso.org/index.php?"+urllib.parse.urlencode({"view":"api.list","ra":f"{RA:.7f}","dec":f"{DEC:.7f}","radius":f"{60/3600:.7f}","format":"json"})
    def parse_vsx(body):
        payload=json.loads(body); rows=payload.get("VSXObjects",{}).get("VSXObject",[])
        rows=[rows] if isinstance(rows,dict) else rows
        matches=[]
        for row in rows:
            try: matches.append({"name":row.get("Name"),"offset_arcsec":round(sep_arcsec(float(row["RA2000"]),float(row["Declination2000"])),3),"variability_type":row.get("VariabilityType")})
            except Exception: continue
        return {"match_count":len(matches),"matches":matches[:10]}
    result["vsx_60arcsec"]=summarize("vsx",vsx_url,20,parse_vsx)
    adql=("SELECT TOP 50 main_id,ra,dec,otype,bibcode FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
          f"CIRCLE('ICRS',{RA},{DEC},{15/3600}))")
    sim_url="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?"+urllib.parse.urlencode({"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"json","QUERY":adql})
    def parse_sim(body):
        payload=json.loads(body); cols=[m["name"] for m in payload.get("metadata",[])]; rows=[dict(zip(cols,r)) for r in payload.get("data",[])]
        return {"match_count":len(rows),"matches":rows[:10]}
    result["simbad_15arcsec"]=summarize("simbad",sim_url,30,parse_sim)
    gaia_adql=("SELECT source_id,ra,dec,phot_variable_flag,has_epoch_photometry,phot_g_mean_mag,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS("
               f"POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{5/3600}))")
    gaia_url="https://gea.esac.esa.int/tap-server/tap/sync?"+urllib.parse.urlencode({"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":gaia_adql})
    def parse_gaia(body):
        return {"rows":list(csv.DictReader(io.StringIO(body)))[:10]}
    result["gaia_dr3_5arcsec_metadata"]=summarize("gaia",gaia_url,45,parse_gaia)
    return result

if __name__=="__main__":
    payload=run(); OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(payload,indent=2)+"\n"); print(json.dumps(payload,indent=2))
