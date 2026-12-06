"""One bounded ESA Gaia Archive TAP query for a fixed pair of Gaia DR3 IDs."""
from __future__ import annotations
import csv, hashlib, io, json, math, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).parent
OUT=ROOT/"evidence"/"gaia-neighbour-query.json"
URL="https://gea.esac.esa.int/tap-server/tap/sync"
IDS=(4281707018268524928,4281707018265731072)
QUERY=("SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag "
       "FROM gaiadr3.gaia_source WHERE source_id IN (4281707018268524928, 4281707018265731072)")
ZTF_EVIDENCE=Path("studies/2026-12-06-gaia-4281707018268524928-ztf-neighbor-attribution/evidence/local-ztf-neighbours.json")

def sep_pa(ra1,dec1,ra2,dec2):
    r1,d1,r2,d2=map(math.radians,(ra1,dec1,ra2,dec2))
    dra=r2-r1
    a=math.sin((d2-d1)/2)**2+math.cos(d1)*math.cos(d2)*math.sin(dra/2)**2
    sep=math.degrees(2*math.asin(math.sqrt(min(1,max(0,a)))))
    y=math.sin(dra)*math.cos(d2)
    x=math.cos(d1)*math.sin(d2)-math.sin(d1)*math.cos(d2)*math.cos(dra)
    pa=math.degrees(math.atan2(y,x))%360
    return sep,pa

def main():
    if OUT.exists(): raise SystemExit(f"Refusing to repeat or overwrite: {OUT}")
    stamp=datetime.now(timezone.utc).isoformat()
    body=urllib.parse.urlencode({"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":QUERY}).encode()
    req=urllib.request.Request(URL,data=body,headers={"User-Agent":"ultrastronomy-neighbour-check/1.0","Content-Type":"application/x-www-form-urlencoded","Accept":"text/csv"})
    try:
        with urllib.request.urlopen(req,timeout=30) as res:
            status=res.status; payload=res.read(65537)
    except urllib.error.HTTPError as e:
        status=e.code; payload=e.read(65537)
    except Exception as e:
        OUT.parent.mkdir(parents=True,exist_ok=True)
        record={"query":QUERY,"endpoint":URL,"requested_at_utc":stamp,"http_status":None,"error_type":type(e).__name__,"error_detail":str(e)[:240],"response_bytes":0,"response_sha256":hashlib.sha256(b"").hexdigest(),"parsed_rows":[]}
        OUT.write_text(json.dumps(record,indent=2)+"\n"); print(json.dumps(record,indent=2)); return 0
    record={"query":QUERY,"endpoint":URL,"requested_at_utc":stamp,"http_status":status,"response_bytes":len(payload),"response_sha256":hashlib.sha256(payload).hexdigest(),"raw_response_retained":False,"parsed_rows":[]}
    if len(payload)>65536:
        record["oversize"]=True
    elif status==200:
        try:
            text=payload.decode("utf-8-sig")
            rows=list(csv.DictReader(io.StringIO(text)))
            record["parsed_rows"]=[{k:(int(v) if k=="source_id" else (float(v) if v not in (None,"", "null", "NULL") else None)) for k,v in row.items()} for row in rows]
            ids=[x.get("source_id") for x in record["parsed_rows"]]
            record["complete_fixed_pair"]=len(rows)==2 and set(ids)==set(IDS)
        except Exception as e:
            record["parse_error"]=f"{type(e).__name__}: {str(e)[:180]}"
    if status==200 and record.get("complete_fixed_pair"):
        byid={r["source_id"]:r for r in record["parsed_rows"]}
        target,neighbor=byid[IDS[0]],byid[IDS[1]]
        sep,pa=sep_pa(target["ra"],target["dec"],neighbor["ra"],neighbor["dec"])
        ztf=json.loads(ZTF_EVIDENCE.read_text())
        ztf_neighbor=next(x for x in ztf["sources"] if x["ztf_objectid"]==488212400046505)
        zsep,zpa=sep_pa(target["ra"],target["dec"],ztf_neighbor["ra_deg"],ztf_neighbor["dec_deg"])
        cross,crosspa=sep_pa(neighbor["ra"],neighbor["dec"],ztf_neighbor["ra_deg"],ztf_neighbor["dec_deg"])
        record["comparison"]={"gaia_pair_separation_arcsec":sep*3600,"gaia_pair_position_angle_deg":pa,"gaia_neighbor_to_ztf_488212400046505_arcsec":cross*3600,"neighbor_to_ztf_position_angle_deg":crosspa,"ztf_neighbor_from_gaia_target_arcsec":zsep*3600,"ztf_neighbor_position_angle_deg":zpa,"epoch_note":"Gaia DR3 catalogue coordinates are compared without proper-motion propagation to the ZTF centroid epoch."}
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(record,indent=2,sort_keys=True)+"\n")
    print(json.dumps(record,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
