"""Local HTTP server, 127.0.0.1 only, stdlib only."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .core import analyze, demo_report

PORT = 18460
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 1846 — Tram and Light Rail Guide</title><style>
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:radial-gradient(900px 500px at 85% -10%,#fb923c33,transparent),#070b14;color:#e8eef8;padding:22px}
header{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;max-width:1220px;margin:0 auto 18px}
h1{font-size:clamp(26px,4vw,42px);margin:0}.slogan{color:#aebdd2;margin:6px 0 0;max-width:720px}
.langs{display:flex;gap:6px;flex-wrap:wrap}.langs button,.pill{background:#ffffff14;border:1px solid #ffffff2b;color:#e8eef8;border-radius:999px;padding:8px 16px;cursor:pointer;font-weight:700}
.langs button.on{background:#fb923c;color:#10131c;border-color:#fb923c}
main{max-width:1220px;margin:auto}.wrap{display:block}.hero{border-radius:36px}.cards{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}
.glass{background:linear-gradient(160deg,#ffffff14,#ffffff08);border:1px solid #ffffff22;border-radius:24px;padding:20px;backdrop-filter:blur(10px);box-shadow:0 18px 50px #0008}
.hero svg{width:100%;height:auto;display:block}
.stats{display:flex;flex-wrap:wrap;gap:12px;margin:16px 0}.stat{flex:1 1 150px}.stat b{font-size:34px;color:#fb923c;display:block}.stat span{color:#aebdd2;font-size:13px;text-transform:uppercase;letter-spacing:.08em}
.controls{display:flex;flex-wrap:wrap;gap:14px;align-items:center;margin:16px 0}.controls label{color:#c7d3e6;font-weight:600}
input[type=range]{accent-color:#fb923c;width:min(280px,70vw)}
.cards{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(270px,1fr))}
.card h3{margin:0 0 4px;font-size:19px}.tag{color:#fb923c;font-weight:700;font-size:13px;text-transform:uppercase;letter-spacing:.06em}
.big{font-size:26px;font-weight:800;margin:10px 0 2px}.detail{color:#aebdd2}.bar{height:10px;background:#ffffff1c;border-radius:99px;overflow:hidden;margin:12px 0 6px}.bar i{display:block;height:100%;background:linear-gradient(90deg,#fb923c,#ffffff);border-radius:99px}
.notes{color:#fcd9a8;font-size:14px;margin:8px 0 0;padding-left:18px}
textarea{width:100%;min-height:110px;background:#0b1220;color:#e8eef8;border:1px solid #ffffff2b;border-radius:16px;padding:12px;font-family:ui-monospace,monospace}
footer{max-width:1220px;margin:22px auto 0;color:#8fa1ba;font-size:14px}
@media(max-width:820px){.wrap{display:block!important}.hero{position:static!important;margin-bottom:16px}}
</style></head><body>
<header><div><h1 data-i="title"></h1><p class="slogan" data-i="slogan"></p></div>
<div class="langs" role="group" aria-label="Language"><button data-lang="en">EN</button><button data-lang="pt">PT</button><button data-lang="es">ES</button></div></header>
<main><div class="wrap">
<section class="glass hero"><svg viewBox="0 0 640 300" role="img" aria-label="tram tracks curve"><path d="M30 275 Q320 90 610 240" fill="none" stroke="#475569" stroke-width="7"/><path d="M30 292 Q320 110 610 258" fill="none" stroke="#fb923c" stroke-width="5"/><path d="M60 60 Q320 30 600 70" fill="none" stroke="#64748b" stroke-width="3"/><rect x="235" y="105" width="190" height="105" rx="20" fill="#2a1a0e" stroke="#fb923c" stroke-width="3"/><rect x="252" y="122" width="42" height="40" rx="7" fill="#bae6fd" opacity=".85"/><rect x="304" y="122" width="42" height="40" rx="7" fill="#bae6fd" opacity=".65"/><rect x="356" y="122" width="42" height="40" rx="7" fill="#bae6fd" opacity=".85"/><rect x="235" y="178" width="190" height="14" fill="#fb923c"/><circle cx="278" cy="222" r="15" fill="#0f172a" stroke="#94a3b8" stroke-width="4"/><circle cx="385" cy="222" r="15" fill="#0f172a" stroke="#94a3b8" stroke-width="4"/><path d="M330 105 L300 62 M330 105 L365 60" stroke="#cbd5e1" stroke-width="4"/></svg>
<div class="stats"><div class="stat"><b id="best">–</b><span data-i="best"></span></div>
<div class="stat"><b id="count">–</b><span data-i="items"></span></div>
<div class="stat"><b id="avg">–</b><span data-i="avg"></span></div></div>
<p class="detail"><span data-i="demo"></span> · <span data-i="chartTitle"></span></p></section>
<section><div class="controls glass"><label><span data-i="filter"></span> <b id="fval">0</b><br>
<input id="filter" type="range" min="0" max="100" value="0"></label>
<button class="pill" id="sort" data-i="sort"></button><button class="pill" id="run" data-i="run"></button></div>
<div class="cards" id="cards"></div>
<div class="glass" style="margin-top:16px"><label data-i="paste"></label>
<textarea id="input" spellcheck="false" placeholder='{"lines":[{"name","from","to","stops","headwayMin","rideMin","fare","heritage","first":"05:30","last":"23:45"}]}'></textarea>
<p><button class="pill" id="analyse" data-i="analyse"></button> <span id="err" class="detail"></span></p></div>
</section></div></main>
<footer data-i="footer"></footer>
<script>
const I18N={"en": {"title": "ARA 1846 — Tram and Light Rail Guide", "slogan": "Headways, heritage lines and the true door-to-door time.", "filter": "Only lines this good (minimum score)", "chartTitle": "Tram line guide score", "best": "Best pick", "items": "Options", "avg": "Average score", "score": "score", "sort": "Sort: best first", "sortAsc": "Sort: worst first", "run": "Reload demo", "paste": "Paste your JSON and analyse it locally", "analyse": "Analyse", "error": "Could not analyse that JSON.", "footer": "Local only · 127.0.0.1 · no network, no telemetry · fictional demo data", "chart": "Score chart", "notes": "Notes", "lang": "Language", "demo": "Deterministic demo"}, "pt": {"title": "ARA 1846 — Guia de Bondes e VLT", "slogan": "Intervalos, linhas históricas e o tempo real porta a porta.", "filter": "Só linhas boas assim (nota mínima)", "chartTitle": "Nota da linha de bonde", "best": "Melhor escolha", "items": "Opções", "avg": "Nota média", "score": "nota", "sort": "Ordenar: melhores primeiro", "sortAsc": "Ordenar: piores primeiro", "run": "Recarregar demo", "paste": "Cole seu JSON e analise localmente", "analyse": "Analisar", "error": "Não foi possível analisar esse JSON.", "footer": "Só local · 127.0.0.1 · sem rede, sem telemetria · dados fictícios da demo", "chart": "Gráfico de notas", "notes": "Observações", "lang": "Idioma", "demo": "Demo determinística"}, "es": {"title": "ARA 1846 — Guía de Tranvías y Tren Ligero", "slogan": "Frecuencias, líneas históricas y el tiempo real puerta a puerta.", "filter": "Solo líneas así de buenas (nota mínima)", "chartTitle": "Nota de la línea de tranvía", "best": "Mejor opción", "items": "Opciones", "avg": "Nota media", "score": "nota", "sort": "Ordenar: mejores primero", "sortAsc": "Ordenar: peores primero", "run": "Recargar demo", "paste": "Pega tu JSON y analízalo localmente", "analyse": "Analizar", "error": "No se pudo analizar ese JSON.", "footer": "Solo local · 127.0.0.1 · sin red, sin telemetría · datos ficticios de la demo", "chart": "Gráfico de notas", "notes": "Notas", "lang": "Idioma", "demo": "Demo determinista"}};
let lang=localStorage.getItem('ara1846-lang')||'en'; if(!I18N[lang])lang='en';
let data=null,asc=false;
function t(k){return I18N[lang][k]||k}
function applyLang(){document.documentElement.lang=lang==='pt'?'pt-BR':lang;document.title=t('title');
 document.querySelectorAll('[data-i]').forEach(e=>{e.textContent=t(e.dataset.i)});
 document.querySelectorAll('[data-lang]').forEach(b=>b.classList.toggle('on',b.dataset.lang===lang));
 document.getElementById('sort').textContent=t(asc?'sortAsc':'sort');render()}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function render(){if(!data)return;const min=+document.getElementById('filter').value;
 document.getElementById('fval').textContent=min;
 const items=data.items.filter(i=>i.score>=min).slice().sort((x,y)=>asc?x.score-y.score:y.score-x.score);
 document.getElementById('best').textContent=data.best;document.getElementById('count').textContent=data.items.length;
 document.getElementById('avg').textContent=(data.items.reduce((s,i)=>s+i.score,0)/data.items.length).toFixed(1);
 document.getElementById('cards').innerHTML=items.map(i=>'<article class="glass card"><div><div class="tag">'+esc(i.tag)+'</div><h3>'+esc(i.name)+'</h3><div class="big">'+esc(i.main)+'</div><div class="detail">'+esc(i.detail)+'</div>'+
 (i.notes&&i.notes.length?'<ul class="notes">'+i.notes.map(n=>'<li>'+esc(n)+'</li>').join('')+'</ul>':'')+
 '</div><div><div class="bar"><i style="width:'+Math.max(0,Math.min(100,i.score))+'%"></i></div><div class="detail">'+i.score.toFixed(1)+' / 100 '+esc(t('score'))+'</div></div></article>').join('')}
function load(){fetch('/api/demo').then(r=>r.json()).then(d=>{data=d;render()})}
document.querySelectorAll('[data-lang]').forEach(b=>b.onclick=()=>{lang=b.dataset.lang;localStorage.setItem('ara1846-lang',lang);applyLang()});
document.getElementById('filter').oninput=render;
document.getElementById('sort').onclick=()=>{asc=!asc;applyLang()};
document.getElementById('run').onclick=load;
document.getElementById('analyse').onclick=()=>{let body;try{body=JSON.parse(document.getElementById('input').value)}catch(e){document.getElementById('err').textContent=t('error');return}
 fetch('/api/guide',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)})
 .then(r=>r.json().then(d=>{if(!r.ok)throw new Error(d.error||'');data=d;document.getElementById('err').textContent='';render()}))
 .catch(()=>{document.getElementById('err').textContent=t('error')})};
applyLang();load();
</script></body></html>
'''


def make_server(port=PORT):
    class Handler(BaseHTTPRequestHandler):
        def _json(self, code, obj):
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                body = PAGE.encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/api/health":
                self._json(200, {"ok": True, "agente": "ara1846", "porta": PORT})
            elif self.path == "/api/demo":
                self._json(200, demo_report())
            else:
                self._json(404, {"ok": False, "error": "not found"})

        def do_POST(self):
            if self.path not in ("/api/guide", "/api/analyze"):
                self._json(404, {"ok": False, "error": "not found"})
                return
            try:
                length = min(int(self.headers.get("Content-Length", 0)), 1_000_000)
                data = json.loads(self.rfile.read(length) or b"{}")
                self._json(200, analyze(data))
            except Exception as exc:
                self._json(400, {"ok": False, "error": str(exc)})

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def serve():
    print(f"ARA 1846 Tram and Light Rail Guide at http://127.0.0.1:{PORT} (local only)")
    make_server().serve_forever()
