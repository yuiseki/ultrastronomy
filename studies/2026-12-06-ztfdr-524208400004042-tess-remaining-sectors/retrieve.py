"""Retrieve only the preregistered remaining p670 TESS sectors once each."""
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
SECTORS=(45,46,49)
CUTOUT_URL="https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
DATA_DIR=data_paths.data_dir()/"tesscut"/"p670-remaining-sectors"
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
    result={"target":"ZTFDR-524208400004042","gaia_dr3_source_id":"3913188786930520064","ra_deg":RA,"dec_deg":DEC,"selected_sector_ids":list(SECTORS),"selection_basis":"all three remaining sectors from the prior committed MAST availability response; no new coverage query","raw_data_committed":False,"cutouts":[]}
    for sector in SECTORS:
        url=CUTOUT_URL+"?"+urllib.parse.urlencode({"ra":RA,"dec":DEC,"x":11,"y":11,"units":"px","sector":sector})
        rec,blob=request(url,128*1024*1024); rec.update({"sector":sector,"request_url":url,"result":"request_failed"})
        if rec.get("http_status")==200 and not rec.get("oversize"):
            try:
                with ZipFile(BytesIO(blob)) as zf:
                    members=zf.infolist()
                    if not members or any(not x.filename.lower().endswith(".fits") for x in members): raise BadZipFile("expected FITS-only ZIP")
                    rec["archive_members"]=[x.filename for x in members]; rec["archive_uncompressed_bytes"]=sum(x.file_size for x in members)
                path=DATA_DIR/f"sector-{sector:04d}-11px.zip"
                if path.exists(): raise FileExistsError(path)
                path.write_bytes(blob); rec["local_path_relative_to_ultra_data_dir"]=str(path.relative_to(data_paths.data_dir())); rec["result"]="saved_outside_git"
            except Exception as exc: rec["format_or_path_error"]=f"{type(exc).__name__}: {str(exc)[:160]}"; rec["result"]="not_saved"
        result["cutouts"].append(rec)
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"sectors":[{k:v for k,v in r.items() if k!="request_url"} for r in result["cutouts"]],"evidence":str(OUT)},indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
