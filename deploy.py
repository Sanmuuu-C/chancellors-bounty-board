"""Deploy to Fly.io Sprite via Sprites API. Token from env, never printed."""
import base64, json, os, urllib.request, urllib.error
API='https://api.sprites.dev/v1'; NAME='chancellor-bounty-board'
H={'Authorization':'Bearer '+os.environ['SPRITES_TOKEN'],'Sprites-Api-Version':'2026-12-01','Content-Type':'application/json'}
def call(m,p,b=None):
 req=urllib.request.Request(API+p,method=m,headers=H,data=json.dumps(b).encode() if b is not None else None)
 try:
  with urllib.request.urlopen(req,timeout=60) as r: return r.status,r.read().decode(errors='replace')
 except urllib.error.HTTPError as e:
  raw=e.read().decode(errors='replace'); print(m,p,e.code,raw[:800]); return e.code,raw
b64=base64.b64encode(open('app.py','rb').read()).decode()
cmd=f"mkdir -p ~/app && echo {b64} | base64 -d > ~/app/app.py && python3 -m py_compile ~/app/app.py && echo APP_OK"
print('write',call('POST',f'/sprites/{NAME}/exec',{'cmd':['bash','-lc',cmd],'timeout_ms':60000}))
svc={'description':'Chancellor Bounty Board web app','desired_state':'running','endpoint':{'port':8080,'protocol':'http'},'process':{'shell':'exec python3 ~/app/app.py','env':{'PORT':'8080'}},'restart':'always'}
c,r=call('PUT',f'/sprites/{NAME}/services/http',svc); print('http-service',c,r[:600])
print('restart',call('POST',f'/sprites/{NAME}/services/http/restart',{}))
print('public-try',call('PUT',f'/sprites/{NAME}',{'url_settings':{'auth':'public'}}))
c,r=call('GET',f'/sprites/{NAME}')
try: d=json.loads(r)
except Exception: d={}
print('DEMO_URL',d.get('url')); print('auth',d.get('url_settings')); print('status',d.get('status'))
print('services',json.dumps(d.get('services'))[:800])
