"""SecondShift dashboard: private owner mode or capped, isolated judge mode."""
import argparse, json, os, threading, time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import agent
ROOT=Path(__file__).resolve().parent
SITES={"Barmo":"https://www.barmo.fi/","SecondShift":"https://girimohan.github.io/secondshift-hackmas/"}
LOCK=threading.Lock()
LIMIT=20
def reserve(now=None):
    now=time.time() if now is None else now
    with agent.db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS demo_budget (at REAL NOT NULL)")
        count,last=c.execute("SELECT COUNT(*),MAX(at) FROM demo_budget").fetchone()
        if count>=LIMIT:return "Demo run limit reached; use captured results."
        if last is not None and now-last<60:return "Please wait a minute between live reviews."
        c.execute("INSERT INTO demo_budget VALUES (?)",(now,))
class Handler(BaseHTTPRequestHandler):
    judge=False
    def reply(self,status,data,mime="application/json; charset=utf-8"):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=True).encode()
        self.send_response(status);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)));self.send_header("X-Content-Type-Options","nosniff");self.send_header("X-Frame-Options","DENY");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=="/":self.reply(200,(ROOT/"index.html").read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/api/config":self.reply(200,{"judge":self.judge,"sites":SITES if self.judge else {}})
        elif self.path=="/api/reports":self.reply(200,agent.history())
        else:self.reply(404,{"error":"Not found"})
    def do_POST(self):
        if self.path!="/api/review":return self.reply(404,{"error":"Not found"})
        if self.headers.get("Content-Type","").split(";")[0]!="application/json":return self.reply(415,{"error":"JSON required"})
        origin=self.headers.get("Origin")
        if origin and urlsplit(origin).netloc!=self.headers.get("Host"):return self.reply(403,{"error":"Cross-origin request refused"})
        if not self.judge and self.headers.get("Host") not in ("127.0.0.1:8782","localhost:8782"):
            return self.reply(403,{"error":"Local owner access only"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=2048:raise ValueError()
            obj=json.loads(self.rfile.read(n))
            if self.judge:
                url=SITES.get(obj.get("site"))
                if not url:return self.reply(400,{"error":"Select an approved demo site."})
            else:
                url=obj.get("url","")
                if not isinstance(url,str):raise ValueError()
                agent.parse(url)
        except (ValueError,TypeError,AttributeError):return self.reply(400,{"error":"Enter a public HTTP(S) URL."})
        if not LOCK.acquire(blocking=False):return self.reply(429,{"error":"A review is already running."})
        try:
            if self.judge:
                message=reserve()
                if message:return self.reply(429,{"error":message})
            self.reply(200,agent.review(url))
        except Exception as exc:self.reply(502,{"error":"Site could not be verified; no claim was made." if self.judge else str(exc)[:180]})
        finally:LOCK.release()
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--judge",action="store_true");args=p.parse_args()
    Handler.judge=args.judge
    if args.judge:os.environ["SECONDSHIFT_DB"]=str(ROOT/"judge-state.sqlite")
    host,port=("0.0.0.0",8080) if args.judge else ("127.0.0.1",8782)
    print("SecondShift desk on port "+str(port),flush=True)
    ThreadingHTTPServer((host,port),Handler).serve_forever()
