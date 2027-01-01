"""Deploy Chancellor's Bounty Board to a Fly.io Sprite via Sprites API.
Token comes from env SPRITES_TOKEN (GitHub Actions secret); never printed.
"""
import base64, json, os, sys, urllib.request, urllib.error
API='https://api.sprites.dev/v1'; NAME='chancellor-bounty-board'
H={'Authorization':'Bearer '+os.environ['SPRITES_TOKEN'],'Sprites-Api-Version':'2026-12-01','Content-Type':'application/json'}
def call(method,path,body=None,ok=(200,201)):
 req=urllib.request.Request(API+path,method=method,headers=H,data=json.dumps(body).encode() if body is not None else None)
 try:
  with urllib.request.urlopen(req,timeout=120) as r: raw=r.read().decode(); return r.status,raw
 except urllib.error.HTTPError as e:
  raw=e.read().decode()
  if e.code in ok: return e.code,raw
  print(method,path,'->',e.code,raw[:2000]); return e.code,raw
def j(raw):
 try: return json.loads(raw)
 except Exception:
  for line in raw.splitlines()[::-1]:
   try: return json.loads(line)
   except Exception: pass
  return {}
# 1. create sprite (ignore already-exists)
code,raw=call('POST','/sprites',{'name':NAME,'labels':['hackmas-2026']},ok=(200,201,409,422))
print('create',code,raw[:1000])
# 2. write app.py inside sprite via exec (base64 to avoid quoting issues)
b64=base64.b64encode(open('app.py','rb').read()).decode()
cmd=f"mkdir -p ~/app && echo {b64} | base64 -d > ~/app/app.py && python3 -m py_compile ~/app/app.py && echo APP_OK && ls -la ~/app"
code,raw=call('POST',f'/sprites/{NAME}/exec',{'cmd':['bash','-lc',cmd],'timeout_ms':120000})
print('exec',code,raw[:3000])
# 3. service on port 8080, public URL
svc={'cmd':'python3','args':['/home/sprite/app/app.py'],'http_port':8080,'needs':[],'env':{'PORT':'8080'}}
code,raw=call('PUT',f'/sprites/{NAME}/services/web',svc)
print('service',code,raw[:2000])
code,raw=call('PUT',f'/sprites/{NAME}',{'url_settings':{'auth':'public'}})
print('public',code,raw[:2000])
code,raw=call('GET',f'/sprites/{NAME}')
data=j(raw); print('sprite',code,json.dumps(data)[:3000])
url=data.get('url') or (data.get('data') or {}).get('url')
print('DEMO_URL',url)
if not url: sys.exit(1)
