"""Best Wi-Fi KIIT starter API. Python standard library only."""
from __future__ import annotations
import json, os, sqlite3, time, uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs, urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get("BEST_WIFI_DB", ROOT / "best_wifi.sqlite3"))
HOST = os.environ.get("BEST_WIFI_HOST", "127.0.0.1")
PORT = int(os.environ.get("BEST_WIFI_PORT", "8788"))
MAX_BODY = 32_000

# Campus-number names sourced from the supplied KIIT distribution graphic and
# public maps. For most campuses, internal blocks/floors are intentionally
# unlisted until verified. Campus 25 labels are based on C25Go.
CAMPUS_NAMES = {
  1:"Admission Office",2:"KIIT Training & Placement",3:"Schools of Applied Sciences and Engineering",
  4:"Chintan Building (Administrative Block)",5:"KIMS",6:"Convention Centre 1",7:"School of Management",
  8:"School of Mechanical Engineering",9:"KIIT International School",10:"First-Year Hostel",11:"Schools of Biotechnology and Chemical Engineering",
  12:"School of Electronics Engineering",13:"KIIT Stadium / Student Activity Centre",14:"KIIT Polytechnic / KIIT-IT",15:"School of Computer Applications",
  16:"School of Law",17:"School of Rural Management and Design",18:"School of Film and Media Sciences",19:"KIIT Transport / CRRIP",
  20:"KIIT Knowledge Tower / Central Library",21:"KIIT Public School / Libraries",22:"Innovation Tower",23:"Postgraduate Hostel",24:"International Residency",
  25:"School of Computer Engineering",26:"International Hostel"
}
# Approximate campus pins already used by the prototype's locator. They are
# campus-level hints, not surveyed building boundaries. Campus 26 has no verified pin.
CAMPUS_POINTS = {
1:(20.346308,85.823736),2:(20.353417,85.818391),3:(20.353934,85.816816),4:(20.354078,85.820326),
5:(20.352955,85.813887),6:(20.353378,85.819387),7:(20.351031,85.819567),8:(20.351585,85.819382),
9:(20.353659,85.811594),10:(20.354800,85.816278),11:(20.360884,85.822929),12:(20.355526,85.820692),
13:(20.356875,85.818540),14:(20.356366,85.815319),15:(20.349959,85.815779),16:(20.362274,85.822875),
17:(20.349349,85.819448),18:(20.356153,85.824076),19:(20.348868,85.816079),20:(20.354281,85.816207),
21:(20.351645,85.815731),22:(20.354518,85.814702),23:(20.348271,85.820358),24:(20.351679,85.821498),
25:(20.364748,85.816926)
}
FLOORS = ["GF", "1F", "2F", "3F"]
FLOOR_NAMES = {"GF":"Ground floor","1F":"First floor","2F":"Second floor","3F":"Third floor"}

def connect():
    con=sqlite3.connect(DB)
    con.row_factory=sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("""CREATE TABLE IF NOT EXISTS measurements (
      id TEXT PRIMARY KEY, created_at TEXT NOT NULL, campus INTEGER NOT NULL,
      structure TEXT NOT NULL, block TEXT NOT NULL DEFAULT '', floor TEXT NOT NULL DEFAULT '',
      zone TEXT NOT NULL, download_mbps REAL NOT NULL, upload_mbps REAL NOT NULL,
      rtt_ms REAL, rssi_dbm INTEGER, platform TEXT NOT NULL DEFAULT 'unknown',
      consent INTEGER NOT NULL, client_id TEXT NOT NULL, location_accuracy_m REAL NOT NULL DEFAULT 0
    )""")
    con.execute("CREATE INDEX IF NOT EXISTS idx_measurements_zone ON measurements(campus,structure,block,floor,zone,created_at)")
    return con

def supabase_ready():
    return bool(os.environ.get("SUPABASE_URL") and (os.environ.get("SUPABASE_SECRET_KEY") or os.environ.get("SUPABASE_SERVICE_ROLE_KEY")))

def supabase_call(path, method="GET", payload=None):
    base=os.environ["SUPABASE_URL"].rstrip("/")
    key=os.environ.get("SUPABASE_SECRET_KEY") or os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    body=json.dumps(payload).encode() if payload is not None else None
    req=Request(f"{base}/rest/v1/{path}",data=body,method=method,headers={"apikey":key,"Authorization":f"Bearer {key}","Content-Type":"application/json","Prefer":"return=representation"})
    with urlopen(req,timeout=12) as response:
        raw=response.read()
        return json.loads(raw) if raw else []

def catalog():
    return [{"id":i,"name":name,"label_status":"map_label","structures": (
      [{"id":"academic","name":"Academic building","blocks":[
        {"id":b,"name":f"Block {b}","floors":[{"id":f,"name":FLOOR_NAMES[f],"zones":[]} for f in FLOORS]} for b in "ABC"]},
       {"id":"kp-25","name":"KP-25 Hostel","label_status":"pin_only_unverified_internals","blocks":[] }]
      if i==25 else [])} for i,name in CAMPUS_NAMES.items()]

def valid_number(x, low, high):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and low<=x<=high

def distance_m(a,b):
    from math import radians, sin, cos, sqrt, atan2
    lat1,lon1=map(radians,a); lat2,lon2=map(radians,b)
    dlat=lat2-lat1; dlon=lon2-lon1
    q=sin(dlat/2)**2+cos(lat1)*cos(lat2)*sin(dlon/2)**2
    return 6371000*2*atan2(sqrt(q),sqrt(1-q))

def recent_client_rows(client_id, since):
    if supabase_ready():
        query=urlencode({"select":"campus,structure,block,floor,zone,created_at","client_id":f"eq.{client_id}","created_at":f"gte.{since}","order":"created_at.desc","limit":"50"})
        return supabase_call(f"measurements?{query}")
    con=connect()
    rows=[dict(r) for r in con.execute("SELECT campus,structure,block,floor,zone,created_at FROM measurements WHERE client_id=? AND created_at>=? ORDER BY created_at DESC LIMIT 50",(client_id,since)).fetchall()]
    con.close(); return rows

class Handler(BaseHTTPRequestHandler):
    server_version="BestWifiAPI/0.1"
    def log_message(self, *_): pass
    def send(self,status,obj):
        data=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(data))); self.send_header("Access-Control-Allow-Origin","*")
        self.send_header("Access-Control-Allow-Headers","Content-Type, X-Client-Id")
        self.send_header("Access-Control-Allow-Methods","GET, POST, OPTIONS")
        self.end_headers(); self.wfile.write(data)
    def do_OPTIONS(self): self.send(204,{})
    def do_GET(self):
        path=urlparse(self.path)
        if path.path in ("/", "/best-wifi-kiit.html"):
            page=(ROOT.parent / "best-wifi-kiit.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Content-Length",str(len(page))); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(page); return
        if path.path=="/health": return self.send(200,{"ok":True,"service":"best-wifi-kiit","database":"supabase" if supabase_ready() else "sqlite-local","time":datetime.now(timezone.utc).isoformat()})
        if path.path in ("/v1/campuses","/v1/locations"): return self.send(200,{"items":catalog()})
        if path.path=="/v1/rankings":
            q=parse_qs(path.query)
            try: campus=int(q.get("campus",[""])[0])
            except ValueError: return self.send(400,{"error":"campus must be a number"})
            if campus not in CAMPUS_NAMES: return self.send(400,{"error":"unknown campus"})
            structure=q.get("structure",["academic"])[0]; block=q.get("block",[""])[0]; floor=q.get("floor",[""])[0]
            since=datetime.fromtimestamp(time.time()-30*86400,timezone.utc).isoformat()
            if supabase_ready():
                params=urlencode({"select":"zone,download_mbps,upload_mbps,rtt_ms,rssi_dbm,created_at","campus":f"eq.{campus}","structure":f"eq.{structure}","block":f"eq.{block}","floor":f"eq.{floor}","created_at":f"gte.{since}","order":"created_at.desc","limit":"10000"})
                rows=supabase_call(f"measurements?{params}")
            else:
                con=connect(); rows=[dict(r) for r in con.execute("SELECT zone, download_mbps,upload_mbps,rtt_ms,rssi_dbm,created_at FROM measurements WHERE campus=? AND structure=? AND block=? AND floor=? AND created_at>=? ORDER BY created_at DESC",(campus,structure,block,floor,since)).fetchall()]; con.close()
            groups={}
            for r in rows: groups.setdefault(r['zone'],[]).append(r)
            def median(a):
                a=sorted(a); n=len(a); return a[n//2] if n%2 else (a[n//2-1]+a[n//2])/2
            out=[]
            for zone,rs in groups.items():
                down=median([r['download_mbps'] for r in rs]); up=median([r['upload_mbps'] for r in rs]); rtts=[r['rtt_ms'] for r in rs if r['rtt_ms'] is not None]; rssis=[r['rssi_dbm'] for r in rs if r['rssi_dbm'] is not None]
                # Robust score uses down/up + RTT where reported; sample count/confidence remain visible.
                score=round(max(0,min(100, .55*min(100,down/1.5)+.25*min(100,up/.5)+.20*(100-min(100,median(rtts)/2 if rtts else 50)))),1)
                out.append({"zone":zone,"samples":len(rs),"median_download_mbps":round(down,2),"median_upload_mbps":round(up,2),"median_rtt_ms":round(median(rtts),1) if rtts else None,"median_rssi_dbm":round(median(rssis)) if rssis else None,"score":score,"confidence":"low" if len(rs)<3 else "medium" if len(rs)<10 else "higher","last_measured_at":rs[0]['created_at']})
            out.sort(key=lambda x:(x['score'],x['samples']),reverse=True)
            eligible=next((x for x in out if x['samples']>=3),None)
            message=("No real student readings yet for this location. Submit the first consented test to start building rankings." if not out else (f"The leading zone needs {3-out[0]['samples']} more recent test(s) before it can be recommended." if not eligible else None))
            return self.send(200,{"campus":campus,"structure":structure,"block":block,"floor":floor,"minimum_samples_for_recommendation":3,"best_zone":eligible,"rankings":out,"message":message})
        if path.path=="/v1/measurements":
            con=connect(); n=con.execute("SELECT COUNT(*) FROM measurements").fetchone()[0]; con.close(); return self.send(200,{"count":n})
        return self.send(404,{"error":"not found"})
    def do_POST(self):
        if urlparse(self.path).path!="/v1/measurements": return self.send(404,{"error":"not found"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<2 or n>MAX_BODY: return self.send(413,{"error":"invalid request size"})
            d=json.loads(self.rfile.read(n))
            campus=d.get("campus"); structure=d.get("structure","academic"); block=d.get("block",""); floor=d.get("floor",""); zone=d.get("zone","")
            if not d.get("consent"): return self.send(400,{"error":"explicit consent is required to contribute this reading"})
            if not isinstance(campus,int) or campus not in CAMPUS_NAMES: return self.send(400,{"error":"unknown campus"})
            if structure not in ("academic","kp-25"): return self.send(400,{"error":"unknown structure"})
            if campus!=25 and structure!="academic": return self.send(400,{"error":"hostel structure not in verified catalog"})
            if structure=="kp-25" and (campus!=25 or block or floor): return self.send(400,{"error":"KP-25 internal block/floor labels are not verified yet; use a confirmed zone label"})
            if campus==25 and structure=="academic" and (block not in "ABC" or floor not in FLOORS): return self.send(400,{"error":"Campus 25 academic readings require Block A, B, or C and GF/1F/2F/3F"})
            if not isinstance(zone,str) or not zone.strip() or len(zone)>120: return self.send(400,{"error":"zone is required (max 120 characters)"})
            if not valid_number(d.get("latitude"),20.30,20.42) or not valid_number(d.get("longitude"),85.75,85.90) or not valid_number(d.get("location_accuracy_m"),0,60): return self.send(400,{"error":"a current KIIT-area location with GPS accuracy of 60 m or better is required"})
            point=CAMPUS_POINTS.get(campus)
            if point and distance_m((d['latitude'],d['longitude']),point)>500: return self.send(400,{"error":"GPS is outside the approximate selected-campus area; confirm the campus and retry"})
            if not valid_number(d.get("download_mbps"),0,100000) or not valid_number(d.get("upload_mbps"),0,100000): return self.send(400,{"error":"valid measured download_mbps and upload_mbps are required"})
            rtt=d.get("rtt_ms"); rssi=d.get("rssi_dbm")
            if rtt is not None and not valid_number(rtt,0,60000): return self.send(400,{"error":"rtt_ms must be between 0 and 60000"})
            if rssi is not None and (not isinstance(rssi,int) or rssi < -120 or rssi > 0): return self.send(400,{"error":"rssi_dbm must be between -120 and 0"})
            client=self.headers.get("X-Client-Id","").strip()
            if not 8<=len(client)<=80 or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in client): return self.send(400,{"error":"valid X-Client-Id is required"})
            now=datetime.now(timezone.utc).isoformat(); recent=recent_client_rows(client,datetime.fromtimestamp(time.time()-86400,timezone.utc).isoformat())
            if len(recent)>=10: return self.send(429,{"error":"daily contribution limit reached for this app installation"})
            duplicate=any(r['campus']==campus and r['structure']==structure and r['block']==block and r['floor']==floor and r['zone']==zone.strip() and r['created_at']>=datetime.fromtimestamp(time.time()-120,timezone.utc).isoformat() for r in recent)
            if duplicate: return self.send(429,{"error":"a reading for this exact zone was just submitted; wait two minutes before repeating"})
            ident=str(uuid.uuid4()); platform=str(d.get("platform","unknown"))[:30]
            # Coordinates are checked for plausibility and accuracy, then discarded;
            # only reported accuracy is retained. Campus/block membership cannot be
            # proven until verified polygons or on-site QR/AP fingerprints exist.
            record={"id":ident,"created_at":now,"campus":campus,"structure":structure,"block":block,"floor":floor,"zone":zone.strip(),"download_mbps":float(d['download_mbps']),"upload_mbps":float(d['upload_mbps']),"rtt_ms":float(rtt) if rtt is not None else None,"rssi_dbm":rssi,"platform":platform,"consent":True,"client_id":client,"location_accuracy_m":float(d['location_accuracy_m'])}
            storage="supabase" if supabase_ready() else "sqlite-local"
            if supabase_ready(): supabase_call("measurements","POST",record)
            else:
                con=connect(); con.execute("INSERT INTO measurements VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",tuple(record[k] for k in ("id","created_at","campus","structure","block","floor","zone","download_mbps","upload_mbps","rtt_ms","rssi_dbm","platform","consent","client_id","location_accuracy_m"))); con.commit(); con.close()
            return self.send(201,{"id":ident,"created_at":now,"accepted":True,"storage":storage,"message":"Reading stored. It will contribute to the zone ranking."})
        except (ValueError,TypeError,json.JSONDecodeError): return self.send(400,{"error":"invalid JSON or field type"})
        except Exception as e: return self.send(500,{"error":"measurement could not be stored","detail":str(e)})

if __name__=="__main__":
    print(f"Best Wi-Fi API at http://{HOST}:{PORT} (Ctrl+C to stop)")
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
