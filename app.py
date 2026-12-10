from http.server import BaseHTTPRequestHandler, HTTPServer

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"Quant Studio - in development"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

print("Open http://localhost:8765  (Ctrl+C to stop)")
HTTPServer(("127.0.0.1", 8765), H).serve_forever()
