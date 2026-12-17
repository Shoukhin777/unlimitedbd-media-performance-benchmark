"""Pure, offline audit logic. No external service calls."""
from datetime import datetime, timezone
import math,statistics

def integer(v, low=0, high=10**12):
    if type(v) is not int or not low<=v<=high: raise ValueError("invalid integer")
    return v

def number(v, low, high):
    if type(v) not in (int,float) or not low<=v<=high or not math.isfinite(v): raise ValueError("invalid number")
    return v

def sequence(v, limit=10000):
    if not isinstance(v,list) or len(v)>limit: raise ValueError("invalid list")
    return v

def label(v):
    if not isinstance(v,str) or not v.strip() or len(v)>256: raise ValueError("invalid identifier")
    return v

def digest(v):
    if not isinstance(v,str) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v): raise ValueError("invalid SHA256")
    return v

def instant(v):
    if not isinstance(v,str): raise ValueError("invalid timestamp")
    t=datetime.fromisoformat(v.replace("Z","+00:00"))
    if t.tzinfo is None: raise ValueError("timezone required")
    return t.astimezone(timezone.utc)


def frame_rows(rows, size=None, limit=1800):
    rows=sequence(rows,limit)
    if not rows: raise ValueError("empty frames")
    if not isinstance(rows[0],list): raise ValueError("invalid frame")
    n=len(rows[0]) if size is None else size
    if not 1<=n<=65536: raise ValueError("invalid frame size")
    if n*len(rows)>2000000: raise ValueError("too many pixels")
    for f in rows:
        if not isinstance(f,list) or len(f)!=n or any(type(x) is not int or not 0<=x<=255 for x in f):
            raise ValueError("invalid pixels")
    return rows

def pcm(s):
    if not isinstance(s,list) or not 1<=len(s)<=1440000 or any(type(x) is not int or not -32768<=x<=32767 for x in s):
        raise ValueError("invalid PCM")
    return s
def audit(d):
    def metrics(x):
        label(x["workload_id"])
        a=sorted(number(v,0.000001,86400) for v in sequence(x["seconds"],100))
        if len(a)<3: raise ValueError("at least three trials")
        return {"median":statistics.median(a),"p95":a[math.ceil(len(a)*.95)-1]}
    if "baseline" not in d:
        return {"state":"measurement_only","candidate":metrics(d["candidate"])}
    a=metrics(d["baseline"]); b=metrics(d["candidate"])
    if d["baseline"]["workload_id"]!=d["candidate"]["workload_id"] or d["baseline"].get("quality_passed") is not True or d["candidate"].get("quality_passed") is not True:
        return {"state":"incomparable","baseline":a,"candidate":b}
    ratio=a["median"]/b["median"]
    return {"state":"measured","speedup":ratio,"meets_target":ratio>=number(d.get("min_speedup",1),0.1,100),
            "baseline":a,"candidate":b}

from media_io import decode_frames,decode_audio,probe,ffjson,local_file

def from_media(path,reference=None):
    import time,hashlib
    p=local_file(path); times=[]; digests=[]
    for i in range(4):
        t=time.perf_counter(); frames=decode_frames(p,32,32,fps=10,max_frames=300)
        elapsed=time.perf_counter()-t
        digest_value=hashlib.sha256(b"".join(bytes(f) for f in frames)).hexdigest()
        if i: times.append(elapsed);digests.append(digest_value)
    if len(set(digests))!=1: raise ValueError("nonreproducible decoded output")
    return {"candidate":{"workload_id":digests[0],"quality_passed":False,"seconds":times}}
