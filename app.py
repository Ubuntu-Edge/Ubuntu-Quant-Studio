import glob, json, os, subprocess, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP_DIR = os.path.dirname(os.path.abspath(__file__))
LLAMA_IMG = os.path.join(APP_DIR, "llama.jpg")
LLAMA_DIR = "C:/llama.cpp"
MODELS_DIR = LLAMA_DIR + "/models"
LEVELS = ["Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M", "Q3_K_M", "Q3_K_S", "Q2_K"]

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quant Studio</title>
<link rel="icon" href="/llama.jpg">
<style>
:root{
  --bg:#e37e43;
  --bg-accent:#f5a21a;
  --cream:#fff6e6;
  --card:#ffffff;
  --sand:#ffe8c2;
  --ink:#18181b;
  --muted:#574b3f;
  --ok:#166534;
  --ok-bg:#dcfce7;
  --warn:#b91c1c;
  --warn-bg:#fee2e2;
  --shadow:5px 5px 0 var(--ink);
}
*{box-sizing:border-box}
html{
  font-size:clamp(16px, 1.15vw, 20px);
  min-height:100%;
  background:
    radial-gradient(circle at 12% 14%, rgba(255,213,74,.45) 0 180px, transparent 181px),
    radial-gradient(circle at 88% 85%, rgba(24,24,27,.10) 0 220px, transparent 221px),
    linear-gradient(145deg, #e37e43 0%, #f0952b 100%);
}
body{
  font-family:"Trebuchet MS","Segoe UI",system-ui,sans-serif;
  color:var(--ink);
  max-width:1260px;
  margin:24px auto;
  padding:0 24px 36px;
}
.shell{
  background:var(--cream);
  border:4px solid var(--ink);
  border-radius:28px;
  box-shadow:10px 10px 0 var(--ink);
  overflow:hidden;
}
.topbar{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:14px;
  flex-wrap:wrap;
  padding:20px 28px;
  background:#ffd54a;
  border-bottom:4px solid var(--ink);
}
.brand{display:flex;align-items:center;gap:14px}
.brand-avatar{
  width:54px;height:54px;
  border-radius:14px;
  border:3px solid var(--ink);
  object-fit:cover;
  object-position:center 12%;
  background:var(--bg);
}
.brand h1{
  margin:0;
  font-size:2rem;
  font-weight:900;
  letter-spacing:.3px;
  line-height:1.05;
}
.brand small{
  display:block;
  margin-top:4px;
  font-size:.88rem;
  font-weight:700;
  color:#3f3529;
}
.pills{display:flex;gap:10px;flex-wrap:wrap}
.pill{
  font-size:.8rem;
  font-weight:800;
  letter-spacing:.4px;
  text-transform:uppercase;
  padding:6px 13px;
  border-radius:999px;
  border:2.5px solid var(--ink);
  background:var(--card);
}
.pill.dark{background:var(--ink);color:#fff}

.grid{
  display:grid;
  grid-template-columns:350px 1fr;
  gap:26px;
  padding:26px 28px 28px;
  align-items:start;
}
@media (max-width:920px){
  .grid{grid-template-columns:1fr}
}

/* Left sidebar: Mascot + Footprint + Guide */
.rail{display:flex;flex-direction:column;gap:16px}
.mascot-card{
  background:var(--card);
  border:3px solid var(--ink);
  border-radius:20px;
  padding:14px;
  box-shadow:var(--shadow);
}
.speech{
  position:relative;
  background:var(--sand);
  border:2.5px solid var(--ink);
  border-radius:14px;
  padding:10px 12px;
  font-size:.88rem;
  font-weight:700;
  line-height:1.35;
  margin-bottom:14px;
}
.speech::after{
  content:"";
  position:absolute;
  bottom:-10px;left:28px;
  width:14px;height:14px;
  background:var(--sand);
  border-right:2.5px solid var(--ink);
  border-bottom:2.5px solid var(--ink);
  transform:rotate(45deg);
}
.llama-frame{
  position:relative;
  background:var(--bg);
  border:3px solid var(--ink);
  border-radius:16px;
  overflow:hidden;
  aspect-ratio:4/4.4;
}
.llama-frame img{
  width:100%;height:100%;
  object-fit:cover;
  object-position:center 20%;
  display:block;
  transition:transform .25s ease;
}
.mascot-card:hover .llama-frame img{transform:scale(1.03)}
.status-badge{
  position:absolute;
  top:10px;right:10px;
  padding:4px 10px;
  border-radius:999px;
  border:2.5px solid var(--ink);
  background:#fff;
  font-size:.72rem;
  font-weight:900;
  letter-spacing:.5px;
  text-transform:uppercase;
  box-shadow:2px 2px 0 var(--ink);
}
.status-badge.running{background:#ffd54a}
.status-badge.ok{background:var(--ok-bg);color:var(--ok)}
.status-badge.warn{background:var(--warn-bg);color:var(--warn)}
body.is-running .llama-frame img{
  animation:bob .7s ease-in-out infinite alternate;
}
@keyframes bob{
  from{transform:translateY(0) scale(1.02)}
  to{transform:translateY(-6px) scale(1.04)}
}

.info-card{
  background:var(--card);
  border:3px solid var(--ink);
  border-radius:18px;
  padding:14px;
  box-shadow:var(--shadow);
}
.card-title{
  margin:0 0 10px;
  font-size:.82rem;
  font-weight:900;
  letter-spacing:.5px;
  text-transform:uppercase;
  color:var(--muted);
}
.meter-row{display:flex;justify-content:space-between;font-size:.86rem;font-weight:700;margin:6px 0 4px}
.bar-track{
  height:12px;
  background:var(--sand);
  border:2px solid var(--ink);
  border-radius:999px;
  overflow:hidden;
}
.bar-fill{
  height:100%;
  width:100%;
  background:var(--bg-accent);
  border-right:2px solid var(--ink);
  transition:width .25s ease;
}
.bar-fill.orig{background:#cbd5e1}
.mini-note{margin:10px 0 0;font-size:.8rem;line-height:1.4;color:var(--muted)}
.steps{margin:0;padding-left:18px;font-size:.85rem;line-height:1.55;color:var(--muted)}
.steps b{color:var(--ink)}

/* Right workspace */
.workspace{display:flex;flex-direction:column;gap:18px}
.setup-banner{
  display:none;
  background:#ffd54a;
  border:3px solid var(--ink);
  border-radius:18px;
  padding:14px 16px;
  box-shadow:var(--shadow);
  font-size:.92rem;
  line-height:1.45;
}
.setup-banner a{color:var(--ink);font-weight:900}

.panel{
  background:var(--card);
  border:3px solid var(--ink);
  border-radius:22px;
  padding:22px 24px;
  box-shadow:var(--shadow);
}
.step-head{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  margin-bottom:12px;
}
.step-label{
  display:flex;
  align-items:center;
  gap:10px;
  font-weight:900;
  font-size:1.1rem;
}
.step-num{
  width:30px;height:30px;
  border-radius:9px;
  background:var(--bg-accent);
  border:2.5px solid var(--ink);
  display:inline-flex;
  align-items:center;
  justify-content:center;
  font-size:.92rem;
  font-weight:900;
}
.row{display:flex;gap:10px;align-items:stretch}
select{
  flex:1;
  min-width:0;
  font-family:inherit;
  font-size:1rem;
  font-weight:700;
  padding:13px 16px;
  background:var(--cream);
  color:var(--ink);
  border:3px solid var(--ink);
  border-radius:14px;
  cursor:pointer;
}
select:focus{outline:3px solid var(--bg-accent);outline-offset:2px}

.badge-line{
  margin-top:10px;
  padding:8px 12px;
  border-radius:12px;
  border:2px solid var(--ink);
  font-size:.85rem;
  font-weight:700;
  line-height:1.4;
}
.badge-line.ok{background:var(--ok-bg);color:var(--ok)}
.badge-line.warn{background:var(--warn-bg);color:var(--warn)}
.badge-line.neutral{background:var(--sand);color:var(--ink)}

/* Level cards */
.levels{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(148px,1fr));
  gap:12px;
}
.lvl{
  text-align:left;
  font-family:inherit;
  background:var(--cream);
  color:var(--ink);
  border:3px solid var(--ink);
  border-radius:16px;
  padding:13px 14px;
  cursor:pointer;
  box-shadow:3px 3px 0 var(--ink);
  transition:transform .08s,box-shadow .08s,background .12s;
  position:relative;
}
.lvl:hover{transform:translate(-1px,-1px);box-shadow:4px 4px 0 var(--ink);background:#fff}
.lvl.active{
  background:#ffd54a;
  transform:translate(2px,2px);
  box-shadow:1px 1px 0 var(--ink);
}
.lvl-top{display:flex;align-items:center;justify-content:space-between;gap:4px}
.lvl-name{font-weight:900;font-size:.95rem}
.lvl-tag{
  font-size:.62rem;
  font-weight:900;
  text-transform:uppercase;
  padding:2px 6px;
  border-radius:999px;
  background:var(--bg);
  color:#fff;
  border:1.5px solid var(--ink);
}
.lvl-desc{font-size:.82rem;color:var(--muted);font-weight:700;margin-top:5px;min-height:1.1em}
.dots{display:flex;gap:4px;margin-top:8px}
.dot{width:12px;height:6px;border-radius:3px;border:1.5px solid var(--ink);background:#fff}
.dot.on{background:var(--ink)}

.hint-box{
  margin-top:12px;
  padding:9px 12px;
  background:var(--sand);
  border:2px solid var(--ink);
  border-radius:12px;
  font-size:.88rem;
  font-weight:700;
}

/* Output & actions */
.out-target{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  flex-wrap:wrap;
  background:var(--cream);
  border:2.5px solid var(--ink);
  border-radius:14px;
  padding:10px 12px;
  font-size:.86rem;
}
.out-target code{
  font-family:ui-monospace,Consolas,monospace;
  font-weight:700;
  word-break:break-all;
}
.exists-tag{
  font-size:.74rem;
  font-weight:900;
  padding:3px 9px;
  border-radius:999px;
  border:2px solid var(--ink);
  background:var(--warn-bg);
  color:var(--warn);
}
.cmd-preview{
  margin-top:10px;
  background:#18181b;
  color:#fde68a;
  border:3px solid var(--ink);
  border-radius:14px;
  padding:10px 12px;
  font-family:ui-monospace,Consolas,monospace;
  font-size:.8rem;
  line-height:1.45;
  word-break:break-all;
}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.btn{
  font-family:inherit;
  font-size:1rem;
  font-weight:900;
  padding:13px 24px;
  border:3px solid var(--ink);
  border-radius:999px;
  cursor:pointer;
  color:var(--ink);
  background:#fff;
  box-shadow:4px 4px 0 var(--ink);
  transition:transform .08s,box-shadow .08s,background .12s;
  display:inline-flex;
  align-items:center;
  gap:10px;
}
.btn:hover:not(:disabled){transform:translate(-1px,-1px);box-shadow:5px 5px 0 var(--ink)}
.btn:active:not(:disabled){transform:translate(3px,3px);box-shadow:1px 1px 0 var(--ink)}
.btn:disabled{opacity:.48;cursor:not-allowed}
.btn-primary{background:var(--bg-accent)}
.btn-small{padding:9px 15px;font-size:.88rem;border-radius:14px}
.btn img{width:24px;height:24px;border-radius:999px;border:2px solid var(--ink);object-fit:cover;object-position:center 15%}

pre#out{
  margin:16px 0 0;
  background:var(--sand);
  border:3px solid var(--ink);
  border-radius:16px;
  padding:14px 16px;
  font-family:ui-monospace,Consolas,monospace;
  font-size:.88rem;
  line-height:1.55;
  white-space:pre-wrap;
  word-break:break-word;
  min-height:76px;
}
pre#out.ok{background:var(--ok-bg);color:var(--ok)}
pre#out.err{background:var(--warn-bg);color:var(--warn)}
</style></head><body>

<div class="shell">
  <header class="topbar">
    <div class="brand">
      <img class="brand-avatar" src="/llama.jpg" alt="Llama mascot">
      <div>
        <h1>Ubuntu Quant Studio</h1>
        <small>Local GGUF model compression &bull; Original files stay untouched</small>
      </div>
    </div>
    <div class="pills">
      <span class="pill">Offline</span>
      <span class="pill">CPU Only</span>
      <span class="pill dark">Zero Cloud</span>
    </div>
  </header>

  <main class="grid">
    <aside class="rail">
      <section class="mascot-card">
        <div class="speech" id="speech">Pick a full-size model and I'll shrink it cleanly.</div>
        <div class="llama-frame">
          <img src="/llama.jpg" alt="Cool llama wearing pixel sunglasses">
          <span class="status-badge" id="statusBadge">Ready</span>
        </div>
      </section>

      <section class="info-card">
        <h2 class="card-title">Size Estimate</h2>
        <div class="meter-row"><span>Original</span><span id="origSize">--</span></div>
        <div class="bar-track"><div class="bar-fill orig"></div></div>
        <div class="meter-row" style="margin-top:10px"><span>Estimated (<span id="estLvl">Q4_K_M</span>)</span><span id="estSize">--</span></div>
        <div class="bar-track"><div class="bar-fill" id="estBar" style="width:32%"></div></div>
        <p class="mini-note" id="estNote">Rough size ratio relative to an F16 source. Actual size varies by architecture.</p>
      </section>

      <section class="info-card">
        <h2 class="card-title">How It Works</h2>
        <ol class="steps">
          <li>Drop a <b>.gguf</b> (F16, BF16, or Q8_0) into <code>C:\llama.cpp\models</code>.</li>
          <li>Choose a compression level (<b>Q4_K_M</b> is the sweet spot).</li>
          <li>Hit <b>Quantize</b> &mdash; a new file is written alongside the original.</li>
        </ol>
      </section>
    </aside>

    <section class="workspace">
      <div id="setup" class="setup-banner"></div>

      <div class="panel">
        <div class="step-head">
          <div class="step-label"><span class="step-num">1</span> Source Model</div>
          <button type="button" class="btn btn-small" id="refreshBtn" title="Rescan models folder">&#8635; Refresh</button>
        </div>
        <div class="row">
          <select id="model" aria-label="Source model"></select>
        </div>
        <div id="warn" class="badge-line neutral">Scanning models folder...</div>
      </div>

      <div class="panel">
        <div class="step-head">
          <div class="step-label"><span class="step-num">2</span> Quantization Level</div>
        </div>
        <div id="levelsGrid" class="levels" role="radiogroup" aria-label="Quantization level"></div>
        <div id="hint" class="hint-box"></div>
      </div>

      <div class="panel">
        <div class="step-head">
          <div class="step-label"><span class="step-num">3</span> Output &amp; Run</div>
        </div>
        <div class="out-target">
          <div>Output: <code id="outPreview">--</code></div>
          <span class="exists-tag" id="existsTag" style="display:none">Already exists</span>
        </div>
        <div class="cmd-preview" id="cmdPreview">llama-quantize.exe ...</div>
        <div class="actions">
          <button type="button" class="btn btn-primary" id="run">
            <img src="/llama.jpg" alt="">
            <span>Quantize Model</span>
          </button>
          <button type="button" class="btn" id="copyBtn">Copy command</button>
        </div>
        <pre id="out">Waiting for your command.</pre>
      </div>
    </section>
  </main>
</div>

<script>
const META = {
  Q8_0:   {tag:'Max',   short:'Near-exact',   dots:5, ratio:0.53, help:'Largest. Closest to the original full-precision model.'},
  Q6_K:   {tag:'',      short:'High fidelity',dots:5, ratio:0.41, help:'Large. Very close to the original with noticeable space savings.'},
  Q5_K_M: {tag:'',      short:'Crisp',        dots:4, ratio:0.35, help:'Good quality, a bit smaller than Q6_K.'},
  Q4_K_M: {tag:'Rec',   short:'Balanced',     dots:3, ratio:0.30, help:'The usual balance of size and quality. Start here.'},
  Q3_K_M: {tag:'',      short:'Compact',      dots:2, ratio:0.24, help:'Smaller footprint. Expect some quality loss.'},
  Q3_K_S: {tag:'',      short:'Tight',        dots:2, ratio:0.21, help:'Smaller still. More noticeable quality loss.'},
  Q2_K:   {tag:'Tiny',  short:'Smallest',     dots:1, ratio:0.17, help:'Smallest file size. Significant quality loss.'}
};

const state = {
  models: [],
  levels: [],
  llamaDir: '',
  llamaOk: false,
  selectedLevel: 'Q4_K_M',
  running: false
};

const el = id => document.getElementById(id);
const modelSel = el('model');
const warnBox = el('warn');
const hintBox = el('hint');
const outBox = el('out');
const runBtn = el('run');
const copyBtn = el('copyBtn');
const refreshBtn = el('refreshBtn');
const speech = el('speech');
const statusBadge = el('statusBadge');

function setStatus(label, cls, talk){
  statusBadge.textContent = label;
  statusBadge.className = 'status-badge' + (cls ? ' ' + cls : '');
  if (talk) speech.textContent = talk;
}

function currentModel(){
  return state.models.find(m => m.name === modelSel.value) || null;
}

function outName(){
  return modelSel.value ? modelSel.value.replace('.gguf','') + '-' + state.selectedLevel + '.gguf' : '';
}

function buildCmd(){
  const m = modelSel.value || '<model.gguf>';
  const o = outName() || '<output.gguf>';
  return (state.llamaDir || 'C:/llama.cpp') + '/llama-quantize.exe ' + m + ' ' + o + ' ' + state.selectedLevel;
}

function renderLevels(){
  const grid = el('levelsGrid');
  grid.innerHTML = '';
  state.levels.forEach(lvl => {
    const m = META[lvl] || {tag:'', short:'', dots:3, ratio:0.3, help:''};
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'lvl' + (lvl === state.selectedLevel ? ' active' : '');
    btn.setAttribute('aria-pressed', lvl === state.selectedLevel ? 'true' : 'false');
    let dotsHtml = '';
    for (let i = 1; i <= 5; i++) dotsHtml += '<span class="dot' + (i <= m.dots ? ' on' : '') + '"></span>';
    btn.innerHTML =
      '<div class="lvl-top"><span class="lvl-name">' + lvl + '</span>' +
      (m.tag ? '<span class="lvl-tag">' + m.tag + '</span>' : '') + '</div>' +
      '<div class="lvl-desc">' + m.short + '</div>' +
      '<div class="dots" title="Quality vs size">' + dotsHtml + '</div>';
    btn.onclick = () => {
      state.selectedLevel = lvl;
      renderLevels();
      updateUI();
    };
    grid.appendChild(btn);
  });
}

function updateUI(){
  const m = currentModel();
  const lvlMeta = META[state.selectedLevel] || {ratio:0.3, help:''};
  hintBox.textContent = state.selectedLevel + ' — ' + lvlMeta.help;
  el('cmdPreview').textContent = buildCmd();

  const out = outName();
  el('outPreview').textContent = out || 'Select a model first';
  const alreadyOut = out && state.models.some(x => x.name === out);
  el('existsTag').style.display = alreadyOut ? 'inline-block' : 'none';

  el('estLvl').textContent = state.selectedLevel;
  if (m) {
    el('origSize').textContent = m.mb + ' MB';
    const n = m.name.toLowerCase();
    const isQ8 = /q8_0/.test(n);
    const ratio = isQ8 ? Math.min(0.95, lvlMeta.ratio / 0.53) : lvlMeta.ratio;
    const estMb = Math.max(1, Math.round(m.mb * ratio));
    el('estSize').textContent = '~' + estMb + ' MB';
    el('estBar').style.width = Math.max(8, Math.min(100, Math.round(ratio * 100))) + '%';
    el('estNote').textContent = isQ8
      ? 'Estimated from a Q8_0 source. Smaller ratios apply to F16/BF16 sources.'
      : 'Rough size ratio relative to an F16/BF16 source. Actual size varies by model.';
  } else {
    el('origSize').textContent = '--';
    el('estSize').textContent = '--';
    el('estBar').style.width = '0%';
  }

  let sourceOk = false;
  if (!state.models.length) {
    warnBox.className = 'badge-line warn';
    warnBox.textContent = 'No .gguf models found in ' + (state.llamaDir || 'C:/llama.cpp') + '/models. Add a full-precision (F16, BF16, or Q8_0) file and click Refresh.';
  } else {
    const n = modelSel.value.toLowerCase();
    const tagged = /q[2-7][_k]|iq/.test(n);
    const full = !tagged && /f16|fp16|bf16|f32|q8_0/.test(n);
    sourceOk = full;
    if (full) {
      warnBox.className = 'badge-line ok';
      warnBox.textContent = 'Looks like a full-precision source — great candidate for compression.';
    } else {
      warnBox.className = 'badge-line warn';
      warnBox.textContent = 'Warning: this file looks already compressed. Shrinking it again loses extra quality and may be refused. Start from F16, BF16, or Q8_0 when you can.';
    }
  }

  runBtn.disabled = state.running || !state.llamaOk || !m;
  copyBtn.disabled = !m;

  if (!state.running) {
    if (!state.llamaOk) {
      setStatus('Setup', 'warn', 'I need llama-quantize.exe in ' + state.llamaDir + ' before we can start.');
    } else if (!m) {
      setStatus('No Models', 'warn', 'Drop a .gguf model into C:\\llama.cpp\\models and hit Refresh.');
    } else if (alreadyOut) {
      setStatus('Exists', 'warn', out + ' is already there — I will not overwrite it.');
    } else if (!sourceOk) {
      setStatus('Careful', 'warn', 'Whoa, that model already looks compressed! Check the warning.');
    } else {
      setStatus('Ready', 'ok', 'Looking sharp! Ready to crush ' + m.name + ' down to ' + state.selectedLevel + '.');
    }
  }
}

async function loadInfo(){
  const prevModel = modelSel.value;
  const info = await fetch('/api/info').then(r => r.json());
  state.models = info.models;
  state.levels = info.levels;
  state.llamaDir = info.llama_dir;
  state.llamaOk = info.llama_ok;

  modelSel.innerHTML = '';
  if (info.models.length) {
    info.models.forEach(m => modelSel.add(new Option(m.name + ' (' + m.mb + ' MB)', m.name)));
    if (prevModel && info.models.some(m => m.name === prevModel)) modelSel.value = prevModel;
  } else {
    modelSel.add(new Option('No .gguf files found in models folder', ''));
  }

  if (!info.llama_ok) {
    el('setup').style.display = 'block';
    el('setup').innerHTML = '<b>Setup needed:</b> <code>llama-quantize.exe</code> was not found in <code>' + info.llama_dir + '</code>. Download the Windows CPU build from <a href="https://github.com/ggml-org/llama.cpp/releases" target="_blank" rel="noopener">the llama.cpp releases page</a> (look for "win" and "cpu"), extract it to that folder, then click Refresh.';
  } else {
    el('setup').style.display = 'none';
  }

  renderLevels();
  updateUI();
}

modelSel.onchange = updateUI;
refreshBtn.onclick = () => loadInfo();

copyBtn.onclick = async () => {
  const cmd = buildCmd();
  try {
    await navigator.clipboard.writeText(cmd);
    copyBtn.textContent = 'Copied!';
    setTimeout(() => { copyBtn.textContent = 'Copy command'; }, 1400);
  } catch {
    outBox.className = '';
    outBox.textContent = cmd;
  }
};

runBtn.onclick = async () => {
  state.running = true;
  document.body.classList.add('is-running');
  outBox.className = '';
  outBox.textContent = 'Running llama-quantize... this can take a minute. Do not close this page.';
  setStatus('Working', 'running', 'Crunching tensors on CPU... hold tight!');
  updateUI();

  try {
    const r = await fetch('/api/quantize', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({model: modelSel.value, level: state.selectedLevel})
    });
    const res = await r.json();
    outBox.textContent = res.message;
    outBox.className = res.ok ? 'ok' : 'err';
    state.running = false;
    document.body.classList.remove('is-running');
    await loadInfo();
    if (res.ok) {
      setStatus('Done!', 'ok', 'Fresh GGUF dropped! Check the log for details.');
    } else {
      setStatus('Notice', 'warn', 'Finished with a note — check the output log below.');
    }
  } catch (e) {
    state.running = false;
    document.body.classList.remove('is-running');
    outBox.className = 'err';
    outBox.textContent = 'Request failed: ' + e;
    setStatus('Error', 'warn', 'Something interrupted the request.');
    updateUI();
  }
};

loadInfo();
</script></body></html>"""

def list_models():
    return [{"name": os.path.basename(f), "mb": round(os.path.getsize(f) / 1048576)}
            for f in sorted(glob.glob(MODELS_DIR + "/*.gguf"))
            if not os.path.basename(f).startswith("imatrix")]

class H(BaseHTTPRequestHandler):
    def _send_bytes(self, data, ctype, status=200):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send(self, body, ctype, status=200):
        self._send_bytes(body.encode("utf-8"), ctype, status)

    def do_GET(self):
        if self.path == "/api/info":
            self._send(json.dumps({"models": list_models(), "levels": LEVELS,
                                   "llama_dir": LLAMA_DIR,
                                   "llama_ok": os.path.exists(LLAMA_DIR + "/llama-quantize.exe")}),
                       "application/json")
        elif self.path == "/llama.jpg":
            if os.path.exists(LLAMA_IMG):
                with open(LLAMA_IMG, "rb") as f:
                    self._send_bytes(f.read(), "image/jpeg")
            else:
                self._send("Not found", "text/plain", 404)
        else:
            self._send(PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/api/quantize":
            return self._send(json.dumps({"ok": False, "message": "Not found"}), "application/json", 404)
        size = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(size) or b"{}")
        names = [m["name"] for m in list_models()]
        if req.get("model") not in names or req.get("level") not in LEVELS:
            return self._send(json.dumps({"ok": False, "message": "Invalid model or level."}), "application/json")
        src = MODELS_DIR + "/" + req["model"]
        out_name = req["model"].replace(".gguf", "") + "-" + req["level"] + ".gguf"
        dst = MODELS_DIR + "/" + out_name
        ok = False
        if os.path.exists(dst):
            msg = out_name + " already exists. Nothing was changed.\nLocation: " + os.path.normpath(dst)
        else:
            t0 = time.time()
            p = subprocess.run([LLAMA_DIR + "/llama-quantize.exe", src, dst, req["level"]],
                               capture_output=True, text=True)
            took = round(time.time() - t0)
            if p.returncode == 0 and os.path.exists(dst):
                ok = True
                mb = round(os.path.getsize(dst) / 1048576)
                msg = "Done in " + str(took) + "s. Wrote " + out_name + " (" + str(mb) + " MB).\nSaved to: " + os.path.normpath(dst)
            else:
                msg = "Failed (exit " + str(p.returncode) + "):\n" + (p.stdout + p.stderr)[-800:]
        self._send(json.dumps({"ok": ok, "message": msg}), "application/json")

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    print("Open http://localhost:8765  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()
