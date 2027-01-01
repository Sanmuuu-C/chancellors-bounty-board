"""Deploy to Fly.io Sprite via Sprites API. Token from env, never printed."""
import base64, json, os, urllib.request, urllib.error
API='https://api.sprites.dev/v1'; NAME='chancellor-bounty-board'
H={'Authorization':'Bearer '+os.environ['SPRITES_TOKEN'],'Sprites-Api-Version':'2026-12-01','Content-Type':'application/json'}
def call(m,p,b=None,ok=(200,201)):
 req=urllib.request.Request(API+p,method=m,headers=H,data=json.dumps(b).encode() if b is not None else None)
 try:
  with urllib.request.urlopen(req,timeout=120) as r: return r.status,r.read().decode()
 except urllib.error.HTTPError as e:
  raw=e.read().decode(); print(m,p,e.code,raw[:1200]); return e.code,raw
def j(raw):
 try: return json.loads(raw)
 except Exception: return {}
print('create',call('POST','/sprites',{'name':NAME},ok=(200,201,409,422))[0])
b64=base64.b64encode(open('app.py','rb').read()).decode()
cmd=f"mkdir -p ~/app && echo {b64} | base64 -d > ~/app/app.py && python3 -m py_compile ~/app/app.py && echo APP_OK"
print('write',call('POST',f'/sprites/{NAME}/exec',{'cmd':['bash','-lc',cmd],'timeout_ms':120000}))
proc={'cmd':'bash','args':['-lc','exec python3 ~/app/app.py'],'env':{'PORT':'8080'}}
for v in [{'name':'web','process':proc,'http_port':8080},{'service':{'name':'web','process':proc,'http_port':8080}},{'name':'web','cmd':'bash','args':['-lc','exec python3 ~/app/app.py'],'http_port':8080,'env':{'PORT':'8080'}}]:
 c,r=call('PUT',f'/sprites/{NAME}/services/web',v,ok=(200,201,400,422)); print('service',c,r[:600])
 if c in (200,201): break
cmd2="pkill -f app/app.py || true; nohup python3 ~/app/app.py > ~/app/app.log 2>&1 & sleep 2; curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/; echo; cat ~/app/app.log"
print('start',call('POST',f'/sprites/{NAME}/exec',{'cmd':['bash','-lc',cmd2],'timeout_ms':60000}))
c,r=call('GET',f'/sprites/{NAME}'); d=j(r); print('DEMO_URL',d.get('url')); print('auth',d.get('url_settings'))
