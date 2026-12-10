import glob, json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

LLAMA_DIR = "C:/llama.cpp"
MODELS_DIR = LLAMA_DIR + "/models"
LEVELS = ["Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M", "Q3_K_M", "Q3_K_S", "Q2_K"]

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>Quant Studio</title>
<style>
body{font-family:system-ui,sans-serif;max-width:600px;margin:40px auto;padding:0 16px}
select,button{font-size:16px;padding:6px;margin:6px 0;display:block}
pre{background:#eee;padding:10px;white-space:pre-wrap}
</style></head><body>
<h1>Quant Studio</h1>
<p>In development. Offline, CPU-only model compression.</p>
<label>Model</label><select id="model"></select>
<label>Quantization level</label><select id="level"></select>
<button id="go">Show command</button>
<pre id="out"></pre>
<script>
fetch('/api/info').then(r=>r.json()).then(info=>{
  info.models.forEach(m=>model.add(new Option(m.name+' ('+m.mb+' MB)', m.name)));
  info.levels.forEach(l=>level.add(new Option(l, l)));
  window.llamaDir = info.llama_dir;
});
go.onclick=()=>{
  out.textContent = window.llamaDir+'/llama-quantize.exe '+model.value+' output-'+level.value+'.gguf '+level.value;
};
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def _send(self, body, ctype):
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/api/info":
            models = [{"name": os.path.basename(f),
                       "mb": round(os.path.getsize(f) / 1048576)}
                      for f in sorted(glob.glob(MODELS_DIR + "/*.gguf"))
                      if not os.path.basename(f).startswith("imatrix")]
            self._send(json.dumps({"models": models, "levels": LEVELS,
                                   "llama_dir": LLAMA_DIR}), "application/json")
        else:
            self._send(PAGE, "text/html; charset=utf-8")

    def log_message(self, *a):
        pass

print("Open http://localhost:8765  (Ctrl+C to stop)")
HTTPServer(("127.0.0.1", 8765), H).serve_forever()
