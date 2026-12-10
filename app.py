import glob, os
from http.server import BaseHTTPRequestHandler, HTTPServer

MODELS_DIR = "C:/llama.cpp/models"

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        lines = ["Quant Studio - in development", "", "Models found:"]
        for f in sorted(glob.glob(MODELS_DIR + "/*.gguf")):
            mb = round(os.path.getsize(f) / 1048576)
            lines.append(f"  {os.path.basename(f)}  ({mb} MB)")
        body = "\n".join(lines).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

print("Open http://localhost:8765  (Ctrl+C to stop)")
HTTPServer(("127.0.0.1", 8765), H).serve_forever()
