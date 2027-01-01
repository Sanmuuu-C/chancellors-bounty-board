"""Chancellor's Bounty Board - Fly.io Hack-mas 2026 (sample data only).
Ugly-sweater Chancellor agent ranks sample hackathons by EV/hour
(prize * win probability / hours), counts down deadlines, one decree/day.
Uses Sprites GitHub connector gateway; no credentials in code.
"""
import json, os, urllib.request
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
CONNECTOR=os.environ.get('GITHUB_CONNECTOR_URL','http://sprite.internal/v1/gateway/github/_j8F5ChZNvmfxhheI0AE_g')
CONTESTS=[('Ugly Sweater Showdown',1000,.20,6,1,'Wear it. Ship it.'),('Agent Winter Games',2500,.08,20,4,'Agents on ice'),('Gingerbread API Jam',500,.35,4,2,'Sweet endpoints'),('Reindeer Router Rally',1500,.12,12,6,'Fastest sleigh'),('Snowglobe Sandbox Cup',3000,.05,30,9,'Tiny worlds'),('Mistletoe MCP Meetup',750,.25,8,3,'Connect everything')]
DECREES=['Ship the ugly sweater first; polish is a luxury of peacetime.','One demo link today beats three perfect repos tomorrow.','Rank by EV/hour, then march on the top bounty.','No card, no paid plan - the treasury stays sealed.','Post the demo publicly; silent agents win no prizes.','Sample data only - never dress guesses as facts.','Countdowns are honest; start before the last hour.']
def github_user():
 try:
  req=urllib.request.Request(CONNECTOR+'/user',headers={'Accept':'application/vnd.github+json'})
  with urllib.request.urlopen(req,timeout=4) as r: return json.load(r).get('login')
 except Exception: return None
def board():
 now=datetime.now(timezone.utc); rows=[]
 for n,prize,p,h,days,theme in CONTESTS:
  ev=prize*p; rows.append(dict(name=n,prize=prize,p=p,hours=h,theme=theme,ev=round(ev),evh=round(ev/h,2),deadline=(now+timedelta(days=days)).isoformat()))
 return sorted(rows,key=lambda r:-r['evh'])
def page():
 rows=board(); user=github_user(); decree=DECREES[date.today().toordinal()%len(DECREES)]
 trs=''.join(f"<tr><td>{i+1}</td><td><b>{r['name']}</b><br><small>{r['theme']}</small></td><td>${r['prize']:,}</td><td>{int(r['p']*100)}%</td><td>{r['hours']}h</td><td>${r['ev']:,}</td><td class=evh>${r['evh']}/h</td><td class=cd data-d='{r['deadline']}'></td></tr>" for i,r in enumerate(rows))
 conn=f'GitHub connector: connected as <b>{user}</b>' if user else 'GitHub connector: configured via Sprites gateway'
 return f"""<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Chancellor's Bounty Board</title><style>body{{font-family:Georgia,serif;background:#1d2b1f;color:#f5eeda;margin:0;padding:24px}}.card{{max-width:880px;margin:auto;background:#fff8e7;color:#33261a;border-radius:16px;padding:28px}}h1{{margin:0}}.sweater{{font-size:64px}}table{{width:100%;border-collapse:collapse}}td,th{{padding:10px;border-bottom:1px dashed #b09a72;text-align:left}}.evh{{font-weight:bold;color:#a33}}.decree{{background:#7a1f1f;color:#ffe9b0;padding:14px;border-radius:10px}}small,footer{{color:#776}}footer{{font-size:13px;margin-top:16px}}</style></head><body><div class=card><div class=sweater>🧑‍⚖️🎄🧶</div><h1>丞相賞金台 · Chancellor's Bounty Board</h1><p>The Chancellor, in his ugliest sweater, ranks sample hackathons by <b>expected value per hour</b> = prize × win probability ÷ hours, and marches the court toward the best bounty before the deadline falls.</p><p class=decree>📜 今日之旨 · Decree: {decree}</p><table><tr><th>#</th><th>Bounty (sample)</th><th>Prize</th><th>Win %</th><th>Hours</th><th>EV</th><th>EV/hour</th><th>Countdown</th></tr>{trs}</table><footer>⚔️ Top order: attack <b>{rows[0]['name']}</b> first (${rows[0]['evh']}/h).<br>🔌 {conn} · Running on a Fly.io Sprite · Sample data only · Fly.io Hack-mas 2026</footer></div><script>function tick(){{document.querySelectorAll('.cd').forEach(e=>{{let s=Math.max(0,(new Date(e.dataset.d)-Date.now())/1000|0);e.textContent=(s/86400|0)+'d '+(s%86400/3600|0)+'h '+(s%3600/60|0)+'m '+(s%60)+'s'}})}}tick();setInterval(tick,1000)</script></body></html>"""
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  body=page().encode() if self.path in ('/','/index.html') else b'ok'
  self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def log_message(self,*a): pass
if __name__=='__main__': HTTPServer(('0.0.0.0',int(os.environ.get('PORT','8080'))),H).serve_forever()
