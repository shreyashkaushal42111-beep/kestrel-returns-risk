"""Start with python server.py, then open http://127.0.0.1:8000."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from risk import ROOT, load_model, lookup_members, score

MODEL = load_model()
MEMBERS = lookup_members()

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,body,mime="application/json"):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.reply(200,(ROOT/"index.html").read_text(encoding="utf-8"),"text/html")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/predict":
            return self.send_error(404)
        try:
            n = int(self.headers.get("Content-Length",0))
            if not 0 < n <= 32768:
                raise ValueError("Send one record of up to 32 KiB.")
            result = score(json.loads(self.rfile.read(n)),MODEL,MEMBERS)
        except (ValueError,TypeError,RecursionError) as exc:
            return self.reply(400,json.dumps({"error":str(exc)}))
        self.reply(200,json.dumps(result))

if __name__ == "__main__":
    print("Kestrel dispatch desk at http://127.0.0.1:8000",flush=True)
    ThreadingHTTPServer(("127.0.0.1",8000),Handler).serve_forever()

