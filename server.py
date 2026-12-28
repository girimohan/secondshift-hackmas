"""Read-only local dashboard. Audit commands run deliberately from CLI."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import agent
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/":data=(Path(__file__).parent/"index.html").read_bytes();mime="text/html; charset=utf-8"
        elif self.path=="/api/reports":data=json.dumps(agent.history(),ensure_ascii=False).encode();mime="application/json"
        else:self.send_error(404);return
        self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)));self.send_header("X-Content-Type-Options","nosniff");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(data)
if __name__=="__main__": 
    print("SecondShift local dashboard: http://127.0.0.1:8782")
    ThreadingHTTPServer(("127.0.0.1",8782),Handler).serve_forever()
