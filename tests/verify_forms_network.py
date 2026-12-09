"""Exercise opt-in LAN routes against the frozen server on its own interface."""
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import urllib.error
import uuid
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from labelstudio.store import Store
from labelstudio.models import Document
case=root/'.installer-qa'/('forms-network-'+uuid.uuid4().hex[:8]);store=Store(case)
store.save_settings(store.settings().model_copy(update={'web_forms_lan':True}))
with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
addresses=[ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if not ip.startswith('127.')]
assert addresses,'No local network interface for LAN acceptance'
base='http://127.0.0.1:'+str(port);remote='http://'+addresses[0]+':'+str(port)
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}));exe=root/'dist/CableLabelStudio/CableLabelStudio.exe'
process=subprocess.Popen([str(exe),'--data-dir',str(case),'--no-browser','--port',str(port)],creationflags=subprocess.CREATE_NO_WINDOW)
try:
    for _ in range(150):
        try:
            with opener.open(base+'/api/bootstrap',timeout=2) as response:boot=json.load(response)
            break
        except OSError:time.sleep(.2)
    else:raise AssertionError('No frozen service')
    body={'name':'Network test','document':Document().model_dump(),'fields':[{'key':'Rack','label':'Rack'}],'pages':[{}]}
    request=urllib.request.Request(base+'/api/web-forms',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','X-Studio-Request':'1','X-CSRF-Token':boot['csrf']})
    with opener.open(request) as response:form=json.load(response)
    with opener.open(remote+form['path']) as response:assert response.status==200
    for path in ('/','/api/bootstrap','/api/web-forms','/static/app.js'):
        try:opener.open(remote+path);raise AssertionError('Remote management exposed: '+path)
        except urllib.error.HTTPError as error:assert error.code==403
    with opener.open(remote+'/api/forms-public/'+form['token']) as response:assert json.load(response)['name']=='Network test'
    report={'passed':True,'checks':['frozen opt-in server accepts shared form over its LAN interface','remote management and private scripts remain forbidden','public form metadata is available on the LAN interface']}
    (root/'verification/forms-network.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
finally:
    subprocess.run([str(exe),'--data-dir',str(case),'--stop'],creationflags=subprocess.CREATE_NO_WINDOW,timeout=20);process.wait(timeout=20)
