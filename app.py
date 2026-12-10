import glob, json, os, subprocess, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LLAMA_DIR = "C:/llama.cpp"
MODELS_DIR = LLAMA_DIR + "/models"
LEVELS = ["Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M", "Q3_K_M", "Q3_K_S", "Q2_K"]

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>Quant Studio</title>
<style>
html{background:linear-gradient(135deg,#0f172a,#1e1b4b) fixed;min-height:100%}
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;max-width:620px;margin:40px auto;padding:28px;color:#e5e7eb;background:rgba(15,23,42,.85);border:1px solid #334155;border-radius:18px;box-shadow:0 20px 50px rgba(0,0,0,.4)}
h1{font-size:2.3rem;margin:0 0 6px;background:linear-gradient(90deg,#22d3ee,#a78bfa);-webkit-background-clip:text;background-clip:text;color:transparent}
p{color:#94a3b8;line-height:1.55}
p b{color:#e5e7eb}
label{display:block;margin-top:16px;font-weight:600;font-size:.9rem;color:#cbd5e1}
select{width:100%;font-size:16px;padding:10px 12px;margin:6px 0;background:#0b1220;color:#e5e7eb;border:1px solid #334155;border-radius:10px}
select:focus{outline:2px solid #22d3ee}
#hint{color:#22d3ee;display:block;margin:2px 0 10px}
#warn{color:#fb7185;margin:4px 0}
button{display:inline-block;font-size:16px;font-weight:600;padding:10px 22px;margin:10px 8px 0 0;border:none;border-radius:10px;cursor:pointer;transition:transform .1s}
button:hover{transform:translateY(-1px)}
#run{background:linear-gradient(90deg,#22d3ee,#a78bfa);color:#0b1220}
#show{background:#1e293b;color:#e5e7eb;border:1px solid #334155}
button:disabled{opacity:.5;cursor:not-allowed}
pre{background:#0b1220;border:1px solid #334155;color:#a7f3d0;padding:14px;border-radius:10px;white-space:pre-wrap;min-height:1.5em;margin-top:18px;font-size:.9rem}
#setup{color:#3b2f00;border-radius:10px;margin-bottom:14px}
#setup a{color:#7a4b00}
</style></head><body>
<h1>Quant Studio</h1>
<div id="setup" style="background:#fff3cd;padding:10px;display:none"></div>
<p>In development. Offline, CPU-only model compression.</p>
<p><b>What this does:</b> it makes a smaller copy of an AI model so it can run on an ordinary computer. Smaller copies lose a little quality. Your original file is never changed.</p>
<p><b>How to use it:</b> 1) pick a model, 2) pick a level, 3) press Quantize. If you are not sure, keep Q4_K_M.</p>
<label>Model</label><select id="model"></select>
<label>Quantization level (smaller number = smaller file, lower quality)</label><select id="level"></select>
<small id="hint"></small>
<p id="warn" style="color:#b00020"></p>
<button id="show">Show command</button>
<button id="run">Quantize</button>
<pre id="out"></pre>
<script>
const HELP = {Q8_0:'Largest. Closest to the original.', Q6_K:'Large. Very close to the original.', Q5_K_M:'Good quality, a bit smaller.', Q4_K_M:'The usual balance of size and quality. Start here.', Q3_K_M:'Smaller. Some quality loss.', Q3_K_S:'Smaller still. More quality loss.', Q2_K:'Smallest. Noticeable quality loss.'};
function outName(){ return model.value.replace('.gguf','') + '-' + level.value + '.gguf'; }
level.onchange = () => { hint.textContent = HELP[level.value] || ''; };
function checkSource(){
  const n = model.value.toLowerCase();
  const tagged = /q[2-7][_k]|iq/.test(n);
  const full = !tagged && /f16|fp16|bf16|f32|q8_0/.test(n);
  warn.textContent = full ? '' : 'Warning: this file looks already compressed. Shrinking it again loses extra quality and may be refused. Start from a full-size F16, BF16 or Q8_0 file when you can.';
}
model.onchange = checkSource;
fetch('/api/info').then(r=>r.json()).then(info=>{
  info.models.forEach(m=>model.add(new Option(m.name+' ('+m.mb+' MB)', m.name)));
  info.levels.forEach(l=>level.add(new Option(l, l)));
  window.llamaDir = info.llama_dir;
  level.value = 'Q4_K_M'; level.onchange(); checkSource();
  if (!info.llama_ok) {
    setup.style.display = 'block';
    setup.innerHTML = '<b>Setup needed:</b> llama.cpp was not found in ' + info.llama_dir + '. Quant Studio needs it to do the work. Download the Windows CPU build from <a href="https://github.com/ggml-org/llama.cpp/releases" target="_blank">the llama.cpp releases page</a> (look for "win" and "cpu"), extract it to that folder, then refresh this page.';
    run.disabled = true;
  }
});
show.onclick=()=>{
  out.textContent = window.llamaDir+'/llama-quantize.exe '+model.value+' '+outName()+' '+level.value;
};
run.onclick=async()=>{
  run.disabled = true;
  out.textContent = 'Running... this can take a minute. Do not close this page.';
  try {
    const r = await fetch('/api/quantize', {method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({model: model.value, level: level.value})});
    out.textContent = (await r.json()).message;
  } catch(e) { out.textContent = 'Request failed: ' + e; }
  run.disabled = false;
};
</script></body></html>"""

def list_models():
    return [{"name": os.path.basename(f), "mb": round(os.path.getsize(f) / 1048576)}
            for f in sorted(glob.glob(MODELS_DIR + "/*.gguf"))
            if not os.path.basename(f).startswith("imatrix")]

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
            self._send(json.dumps({"models": list_models(), "levels": LEVELS,
                                   "llama_dir": LLAMA_DIR,
                                   "llama_ok": os.path.exists(LLAMA_DIR + "/llama-quantize.exe")}),
                       "application/json")
        else:
            self._send(PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/api/quantize":
            return self._send(json.dumps({"message": "Not found"}), "application/json")
        size = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(size) or b"{}")
        names = [m["name"] for m in list_models()]
        if req.get("model") not in names or req.get("level") not in LEVELS:
            return self._send(json.dumps({"message": "Invalid model or level."}), "application/json")
        src = MODELS_DIR + "/" + req["model"]
        out_name = req["model"].replace(".gguf", "") + "-" + req["level"] + ".gguf"
        dst = MODELS_DIR + "/" + out_name
        if os.path.exists(dst):
            msg = out_name + " already exists. Nothing was changed.\nLocation: " + os.path.normpath(dst)
        else:
            t0 = time.time()
            p = subprocess.run([LLAMA_DIR + "/llama-quantize.exe", src, dst, req["level"]],
                               capture_output=True, text=True)
            took = round(time.time() - t0)
            if p.returncode == 0 and os.path.exists(dst):
                mb = round(os.path.getsize(dst) / 1048576)
                msg = "Done in " + str(took) + "s. Wrote " + out_name + " (" + str(mb) + " MB).\nSaved to: " + os.path.normpath(dst)
            else:
                msg = "Failed (exit " + str(p.returncode) + "):\n" + (p.stdout + p.stderr)[-800:]
        self._send(json.dumps({"message": msg}), "application/json")

    def log_message(self, *a):
        pass

print("Open http://localhost:8765  (Ctrl+C to stop)")
ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
