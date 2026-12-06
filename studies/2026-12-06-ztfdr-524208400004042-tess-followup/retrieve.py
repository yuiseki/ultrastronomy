"""One bounded MAST TESSCut retrieval following plan.md."""
from __future__ import annotations
import hashlib, json, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from ultrastronomy import data_paths

ROOT=Path(__file__).parent
OUT=ROOT/"evidence"/"retrieval.json"
RA,DEC=177.01401539414914,10.41669041423491
SECTOR_URL="https://mast.stsci.edu/tesscut/api/v0.1/sector"
CUTOUT_URL="https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
DATA_DIR=data_paths.data_dir()/"tesscut"/"p670-ZTFDR-524208400004042"
USER_AGENT="ultrastronomy-independent-validation/1.0"

def request(url,limit):
    stamp=datetime.now(timezone.utc).isoformat()
    req=urllib.request.Request(url,headers={"User-Agent":USER_AGENT,"Accept":"application/json,application/zip"})
    try:
        with urllib.request.urlopen(req,timeout=120) as res:
            status=res.status; ctype=res.headers.get("Content-Type"); body=res.read(limit+1)
    except urllib.error.HTTPError as exc:
        status=exc.code; ctype=exc.headers.get("Content-Type"); body=exc.read(limit+1)
    except Exception as exc:
        return {"requested_at_utc":stamp,"http_status":None,"service_error":type(exc).__name__,"error_detail":str(exc)[:240],"response_bytes":0,"response_sha256":hashlib.sha256(b"").hexdigest()},b""
    rec={"requested_at_utc":stamp,"http_status":status,"content_type":ctype,"response_bytes":len(body),"response_sha256":hashlib.sha256(body).hexdigest()}
    if len(body)>limit: rec["oversize"]=True; return rec,b""
    return rec,body

def main():
    if OUT.exists(): raise SystemExit(f"Refusing to repeat retrieval: {OUT}")
    DATA_DIR.mkdir(parents=True,exist_ok=True)
    record={"target":"ZTFDR-524208400004042","ra_deg":RA,"dec_deg":DEC,"gaia_dr3_source_id":"3913188786930520064","raw_data_committed":False}
    url=SECTOR_URL+"?"+urllib.parse.urlencode({"ra":RA,"dec":DEC})
    meta,body=request(url,2*1024*1024); meta["request_url"]=url; meta["available_sectors"]=[]
    if meta.get("http_status")==200 and not meta.get("oversize"):
        try: meta["available_sectors"]=json.loads(body.decode("utf-8")).get("results",[])
        except Exception as exc: meta["parse_error"]=type(exc).__name__
    record["sector_query"]=meta
    sectors=sorted({int(x["sector"]) for x in meta["available_sectors"] if x.get("sector") is not None})
    selected=sorted(set((sectors[0],sectors[-1]))) if sectors else []
    record["selected_sector_ids"]=selected; record["cutouts"]=[]
    for sector in selected:
        cuturl=CUTOUT_URL+"?"+urllib.parse.urlencode({"ra":RA,"dec":DEC,"x":11,"y":11,"units":"px","sector":sector})
        item,blob=request(cuturl,128*1024*1024); item.update({"sector":sector,"request_url":cuturl,"result":"request_failed"})
        if item.get("http_status")==200 and not item.get("oversize"):
            try:
                with ZipFile(BytesIO(blob)) as zf:
                    members=zf.infolist()
                    if not members or any(not m.filename.lower().endswith(".fits") for m in members): raise BadZipFile("expected FITS-only ZIP")
                    item["archive_members"]=[m.filename for m in members]
                    item["archive_uncompressed_bytes"]=sum(m.file_size for m in members)
                path=DATA_DIR/f"sector-{sector:04d}-11px.zip"
                if path.exists(): raise FileExistsError(path)
                path.write_bytes(blob); item["local_path_relative_to_ultra_data_dir"]=str(path.relative_to(data_paths.data_dir())); item["result"]="saved_outside_git"
            except Exception as exc: item["format_or_path_error"]=f"{type(exc).__name__}: {str(exc)[:160]}"; item["result"]="not_saved"
        record["cutouts"].append(item)
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(record,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"sector_query_status":meta.get("http_status"),"available_sector_count":len(meta["available_sectors"]),"selected_sector_ids":selected,"cutouts":[{k:v for k,v in x.items() if k!="request_url"} for x in record["cutouts"]],"evidence":str(OUT)},indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
