"""Smoke-test release 1.6.0 features using only the frozen application server."""
import io
import re
import csv
import zipfile
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import uuid
from openpyxl import Workbook,load_workbook
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from labelstudio.store import Store
from labelstudio.models import Document,Label,Element,CutSettings

case=root/'.installer-qa'/('package-update-'+uuid.uuid4().hex[:8]);case.mkdir(parents=True)
data=case/'data';source=case/'live.xlsx'
book=Workbook();book.active.title='First';book.active.append(['Name','_sheet','_sheet_value']);book.active.append(['OLD','keep','also-keep'])
tab=book.create_sheet('Second');tab.append(['Name']);tab.append(['SECOND']);tab=book.create_sheet('Status');tab.append(['RecordID','PrintStatus','Text']);tab.append(['R001','PENDING','First']);tab.append(['R002','PENDING','Second']);book.save(source);book.close()
store=Store(data);item=store.save_resource(store.user('local'),'source','live.xlsx',{'linked_path':str(source),'live':True},'private')
with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
app=root/'dist'/'CableLabelStudio'/'CableLabelStudio.exe'
process=subprocess.Popen([str(app),'--data-dir',str(data),'--no-browser','--port',str(port)],creationflags=subprocess.CREATE_NO_WINDOW)
headers={'X-Studio-Request':'1'};checks=[]
def api(path,body=None,method=None):
    request=urllib.request.Request(f'http://127.0.0.1:{port}'+path,data=json.dumps(body).encode() if body is not None else None,headers=headers|({'Content-Type':'application/json'} if body is not None else {}),method=method)
    with urllib.request.urlopen(request,timeout=30) as response:return json.load(response)
try:
    end=time.time()+45
    while time.time()<end:
        try:boot=api('/api/bootstrap');break
        except Exception:time.sleep(.2)
    else:raise AssertionError('Frozen app did not start')
    headers['X-CSRF-Token']=boot['csrf']
    assert boot['version']=='1.6.0' and boot['creator']=='Amir Rahimi' and boot['license']=='MIT'
    checks.append('frozen version, creator, project and MIT metadata')
    with urllib.request.urlopen(f'http://127.0.0.1:{port}/') as response:index=response.read().decode()
    scripts=re.findall(r'<script defer src="([^"]+)"',index)
    assert len(scripts)==8 and any('/editor.js?' in name for name in scripts)
    for script in scripts:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}'+script) as response:assert response.status==200 and len(response.read())>100
    checks.append('frozen package serves all eight UI modules including the designer toolbar and panels')
    import http.cookiejar
    form=api('/api/web-forms',{'name':'Frozen form','document':Document(pages=[Label(elements=[Element(text='{@prefix:Code}{Code}',y=5)])]).model_dump(),'fields':[{'key':'Code','label':'Code','prefix':'CAB-'},{'key':'Date','label':'Date','type':'jalali'}],'pages':[{'lines':1,'overflow':'auto'}],'show_status':False,'allow_font_size':True,'allow_bold':True,'allow_underline':True,'allow_copies':True,'max_copies':5,'show_saved_rows':True,'allow_save_rows':True,'allow_manage_rows':True})
    public=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    public_url=f'http://127.0.0.1:{port}/api/forms-public/'+form['token']
    with public.open(public_url) as response:form_boot=json.load(response)
    def public_post(action,values,options=None,**extra):
        request=urllib.request.Request(public_url+'/'+action,data=json.dumps({'values':values,'request_id':'a'*32,**({'options':options} if options is not None else {}),**extra}).encode(),headers={'Content-Type':'application/json','X-Studio-Request':'1','X-CSRF-Token':form_boot['csrf'],'X-Form-Identity':form_boot['history_key']})
        with public.open(request) as response:return json.load(response)
    assert public_post('values',{'Code':'123','Date':'1403/12/30'})['saved']
    with public.open(public_url) as response:assert json.load(response)['last_values']['Code']=='123'
    checks.append('frozen private form values are saved and restored without printing')
    preferences={'font_size':9,'bold':True,'underline':True,'copies':3}
    assert public_post('values',{'Code':'123','Date':'1403/12/30'},preferences)['saved']
    with public.open(public_url) as response:assert json.load(response)['options']==preferences
    regular=public_post('preview',{'Code':'123','Date':'1403/12/30'})['pages'][0]['image']
    styled=public_post('preview',{'Code':'123','Date':'1403/12/30'},preferences)['pages'][0]['image']
    assert regular!=styled
    checks.append('frozen authorized print preferences persist and affect the rendered preview')

    assert (app.parent/'CableLabelStudio-Calendar.exe').is_file()
    assert public_post('preview',{'Code':'123','Date':'1403/12/30'})['pages'][0]['image'].startswith('data:image/png')
    checks.append('frozen shared form previews data/prefix and validates Persian leap date using bundled Windows calendar helper')
    failed=public_post('print',{'Code':'123','Date':'1403/12/30'})
    assert failed['error']=='PRINT_FAILED' and public_post('print',{'Code':'123','Date':'1403/12/30'})['id']==failed['id']
    assert len(api('/api/web-form-reports'))==1
    try:public.open(public_url+'/printer');raise AssertionError('Hidden status exposed')
    except urllib.error.HTTPError as error:assert error.code==403
    checks.append('frozen public print failure is reported once, replay is safe and hidden printer status is denied')
    snapshot=public_post('print',{'Code':'123','Date':'1403/12/30'},save_row=True,request_id='b'*32)
    assert snapshot['error']=='PRINT_FAILED'
    assert public_post('print',{'Code':'123','Date':'1403/12/30'},save_row=True,request_id='b'*32)['id']==snapshot['id']
    with public.open(public_url+'/rows') as response:stored_rows=json.load(response)['rows']
    assert len(stored_rows)==1 and stored_rows[0]['name']=='1'
    saved_row_id=stored_rows[0]['id']
    rename=urllib.request.Request(public_url+'/rows/'+saved_row_id+'/rename',data=json.dumps({'name':'Saved row'}).encode(),headers={'Content-Type':'application/json','X-Studio-Request':'1','X-CSRF-Token':form_boot['csrf'],'X-Form-Identity':form_boot['history_key']})
    with public.open(rename) as response:assert json.load(response)['ok']
    assert public_post('rows/'+saved_row_id+'/edit',{'Code':'Changed','Date':'1403/12/30'})['ok']
    saved_print=public_post('print',{},saved_row_id=saved_row_id,request_id='c'*32)
    assert saved_print['error']=='PRINT_FAILED'
    stale=urllib.request.Request(public_url+'/print',data=json.dumps({'values':{'Code':'wrong account','Date':'1403/12/30'},'save_row':True,'request_id':'d'*32}).encode(),headers={'Content-Type':'application/json','X-Studio-Request':'1','X-CSRF-Token':form_boot['csrf'],'X-Form-Identity':'stale'})
    try:public.open(stale);raise AssertionError('Stale account context saved a row')
    except urllib.error.HTTPError as error:assert error.code==409
    with public.open(public_url+'/rows') as response:assert len(json.load(response)['rows'])==1
    checks.append('frozen shared rows save once per command, rename/edit/reprint and do not duplicate on replay')



    rows=api('/api/data/read',{'source':item['id'],'sheets':['First','Second']})['records']
    assert len(rows)==2 and rows[0]['_sheet']=='First' and rows[0]['_sheet_value']=='also-keep' and rows[0]['_sheet_value_2']=='keep'
    checks.append('frozen multi-sheet reader preserves user columns and worksheet identity')
    book=load_workbook(source);book['First']['A2']='SAVED';book.save(source);book.close()
    doc=Document(pages=[Label(elements=[Element(text='{Name}')])]).model_dump()
    value=api('/api/preview',{'document':doc,'source':item['id'],'sheets':['First']})
    assert value['row']['Name']=='SAVED'
    checks.append('frozen preview rereads externally saved workbook without upload')
    doc=Document(pages=[Label(model='PT-P900W',width=36,quality='high',elements=[Element(text='سلام')])]).model_dump()
    value=api('/api/preview',{'document':doc})
    assert value['resolution']==[720,360] and value['driver_controls']
    checks.append('frozen additional-model renderer and driver capability metadata')
    assert api('/api/updates')['state']=='idle'
    checks.append('frozen persistent update API and bundled native helper')
    assert (app.parent/'CableLabelStudio-Update.exe').is_file()
    # Regression must exercise HTTPS from the frozen executable, not only from Python.
    api('/api/updates/check',{})
    deadline=time.time()+45
    while time.time()<deadline:
        status=api('/api/updates')
        if status['state'] not in ('idle','checking'):break
        time.sleep(.2)
    assert status['state'] in ('available','up_to_date') and not status.get('error'),status
    assert status.get('release',{}).get('version')
    checks.append('real GitHub HTTPS release check succeeds inside frozen executable')
    none=CutSettings(**{key:'none' for key in CutSettings.model_fields}).model_dump()
    design=Document(name='saved-cuts',pages=[Label(persian_digits=True,elements=[Element(text='{Name}-123',y=22)])])
    fixed=api('/api/design/center',{'document':design.model_dump(),'row':{'Name':'A'},'axis':'width','element_id':'text1'})['document']
    assert fixed['pages'][0]['elements'][0]['y']<22
    assert api('/api/preview',{'document':fixed,'row':{'Name':'A'}})['image'].startswith('data:image/png')
    checks.append('frozen measured centering repairs out-of-page text and renders Persian digits')
    saved=api('/api/resources',{'name':'saved-cuts','kind':'document','scope':'private','payload':fixed})
    changed=api('/api/resources/'+saved['id']+'/cut-settings',{'cut_settings':none},'PATCH')
    assert changed['payload']['pages'][0]['persian_digits']
    assert changed['payload']['cut_settings']==none
    assert api('/api/printing/defaults')['cut_settings']['cut_end_file']=='full'
    checks.append('frozen file cuts save independently of general cuts and retain page digit preference')
    second=Document(name='second',cut_settings=CutSettings(**{key:'full' for key in CutSettings.model_fields})).model_dump()
    job=api('/api/jobs',{'documents':[changed['payload'],second],'records':[{'Name':'A'}],'simulation':True})
    deadline=time.time()+30
    while time.time()<deadline:
        status=api('/api/jobs/'+job['id']+'/status')
        if status['state'] in ('simulated','failed'):break
        time.sleep(.1)
    assert status['state']=='simulated' and status['simulated']==2,status
    for number,expected in [(1,0),(2,0)]:
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/jobs/{job["id"]}/artifacts/{number}/prn') as response:raw=response.read()
        assert raw[raw.index(b'\x1biM')+3]==expected
    checks.append('frozen multi-file job uses each file cut policy and exposes lightweight status')
    # The user's reported batch: one page/record, five copies, half between,
    # full only at the very end. Check wire headers and terminators, not counts alone.
    chain=Document(cut_settings=CutSettings(cut_between_pages='half',cut_end_file='full')).model_dump()
    batch=api('/api/jobs',{'documents':[chain],'records':[{}],'copies':5,'simulation':True})
    deadline=time.time()+30
    while time.time()<deadline:
        status=api('/api/jobs/'+batch['id']+'/status')
        if status['state'] in ('simulated','failed'):break
        time.sleep(.1)
    assert status['state']=='simulated' and status['simulated']==5,status
    for number in range(1,6):
        with urllib.request.urlopen(f'http://127.0.0.1:{port}/api/jobs/{batch["id"]}/artifacts/{number}/prn') as response:raw=response.read()
        assert raw[raw.index(b'\x1biM')+3]==0
        assert raw[raw.index(b'\x1biK')+3]==(8 if number==5 else 4)
        assert raw[-1]==(0x1a if number==5 else 0x0c)
    checks.append('frozen five-copy batch has four half-cut chained pages and only one final full-cut command')
    grouped_policy={'cut_between_pages':'none','cut_end_record':'none','cut_between_repeats':'half','cut_between_files':'full','cut_end_file':'full'}
    grouped_docs=[Document(name=name,cut_settings=grouped_policy,pages=[Label(name=str(n),elements=[Element(text=name+str(n))]) for n in (1,2,3)]).model_dump() for name in ('A','B')]
    grouped=api('/api/jobs',{'documents':grouped_docs,'file_copies':4,'simulation':True})['id']
    deadline=time.time()+30
    while time.time()<deadline:
        grouped_status=api('/api/jobs/'+grouped+'/status')
        if grouped_status['state'] in ('simulated','failed'):break
        time.sleep(.1)
    assert grouped_status['state']=='simulated' and grouped_status['simulated']==24,grouped_status
    packets=[p.read_bytes() for p in sorted((data/'jobs'/grouped).glob('*.prn'))]
    fields=[(raw[raw.index(b'\x1biM')+3],raw[raw.index(b'\x1biK')+3],raw[-1]) for raw in packets]
    expected=[(0,0,0x0c) if n%3 else (0,4,0x0c) for n in range(1,25)]
    expected[11]=(0x40,0,0x0c);expected[23]=(0,8,0x1a)
    assert fields==expected
    checks.append('frozen two-file three-page four-copy batch has six half cuts and two full cuts')

    status_url='/api/sources/'+item['id']+'/status'
    selection=dict(sheets=['Status'],key_column='RecordID',status_column='PrintStatus')
    before=source.read_bytes();snapshot=api(status_url+'/inspect',selection)
    edited=api(status_url+'/apply',selection|dict(fingerprint=snapshot['fingerprint'],updates=[dict(sheet='Status',key='R001',expected_status='PENDING',status='OK')]))
    assert edited['changed']==1 and edited['device']['state']=='pending_transfer'
    history=api(status_url+'/history')
    with urllib.request.urlopen(f'http://127.0.0.1:{port}'+history[0]['backup_url']) as response:assert response.read()==before
    checks.append('frozen original Excel status write creates an exact owner backup')
    exchange=api(status_url+'/export',selection)
    with urllib.request.urlopen(f'http://127.0.0.1:{port}'+exchange['download_url']) as response:csv_rows=list(csv.DictReader(io.StringIO(response.read().decode('utf-8-sig'))))
    csv_rows[1]['PrintStatus']='OK';output=io.StringIO(newline='')
    writer=csv.DictWriter(output,fieldnames=['ExchangeID','Sheet','RecordID','PrintStatus']);writer.writeheader();writer.writerows(csv_rows)
    boundary='StudioSmoke'+uuid.uuid4().hex
    upload=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="status.csv"\r\nContent-Type: text/csv\r\n\r\n'.encode()+output.getvalue().encode()+f'\r\n--{boundary}--\r\n'.encode())
    request=urllib.request.Request(f'http://127.0.0.1:{port}'+status_url+'/import-preview',data=upload,headers=headers|{'Content-Type':'multipart/form-data; boundary='+boundary})
    before=source.read_bytes()
    with urllib.request.urlopen(request,timeout=30) as response:plan=json.load(response)
    assert not plan['automatic_device_readback'] and len(plan['updates'])==1 and not plan['conflicts'] and source.read_bytes()==before
    applied=api('/api/status/imports/'+plan['id']+'/apply',{})
    assert applied['changed']==1 and api('/api/status/imports/'+plan['id']+'/apply',{})['event']==applied['event']
    checks.append('frozen CSV exchange requires review and explicit idempotent application')
    native_doc=Document(pages=[Label(elements=[Element(text='{Name}',y=5)])]).model_dump()
    bundle=api('/api/standalone/prepare',{'document':native_doc,'records':[{'Name':'One'},{'Name':'Two'}]})
    with urllib.request.urlopen(f'http://127.0.0.1:{port}'+bundle['download_url']) as response:bundle_raw=response.read()
    with zipfile.ZipFile(io.BytesIO(bundle_raw)) as archive:
        manifest=json.loads(archive.read('manifest.json'))
        assert manifest['device_state']=='not_transferred' and manifest['hardware_tested'] is False and len(manifest['templates'])==2
        assert all('README.'+lang+'.txt' in archive.namelist() for lang in ('fa','en','ar'))
        assert 'labels.csv' in archive.namelist()
        with zipfile.ZipFile(io.BytesIO(archive.read('label-001.lbx'))) as label:
            assert set(label.namelist())=={'label.xml','prop.xml','Object0.bmp'}
            assert int.from_bytes(label.read('Object0.bmp')[28:30],'little')==32
    checks.append('frozen experimental native package contains static LBX images, row mapping and three guides')
    tools=api('/api/standalone/tools')
    assert all(isinstance(tools[k],bool) for k in ('editor','transfer','network')),tools
    checks.append('frozen Brother tool detection runs without launching or transferring')
    # Publish only selected source sheets; public clients never supply file paths or values.
    source_form=api('/api/web-forms',{'name':'Frozen source form','document':Document(pages=[Label(elements=[Element(text='{Name}',y=5)])]).model_dump(),'fields':[{'key':'Name','label':'Name'}],'pages':[{'lines':1,'overflow':'auto'}],'source':{'resource':item['id'],'sheets':['First','Second'],'mapping':{'Name':'Name'}}})
    source_url=f'http://127.0.0.1:{port}/api/forms-public/'+source_form['token']
    source_public=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    with source_public.open(source_url) as response:source_boot=json.load(response)
    def source_api(path,body=None):
        request=urllib.request.Request(source_url+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json','X-Studio-Request':'1','X-CSRF-Token':source_boot['csrf'],'X-Form-Identity':source_boot['history_key']})
        with source_public.open(request) as response:return json.load(response)
    assert [s['name'] for s in source_api('/source')['sheets']]==['First','Second']
    source_first=source_api('/source/records?sheet=First&sort=Name&order=desc')['records'][0]
    source_second=source_api('/source/records?sheet=Second')['records'][0]
    assert source_first['values']['Name']=='SAVED' and source_second['values']['Name']=='SECOND'
    checks.append('frozen attached live workbook publishes selected sheets, sortable records and mapped fields')
    source_request={'values':{},'source_record':source_first['key'],'request_id':'e'*32}
    source_failed=source_api('/print',source_request);assert source_failed['error']=='PRINT_FAILED'
    book=load_workbook(source);book['First']['A2']='CHANGED';book.save(source);book.close()
    assert source_api('/print',source_request)['id']==source_failed['id']
    assert source_api('/source-ok',{'key':source_second['key'],'ok':True})['ok']
    checks.append('frozen source print replay remains one request after live-file edits; shared OK is stored separately')
    subprocess.run([str(app),'--data-dir',str(data),'--stop'],creationflags=subprocess.CREATE_NO_WINDOW,timeout=20)
    process.wait(timeout=20)
    process=subprocess.Popen([str(app),'--data-dir',str(data),'--no-browser','--port',str(port)],creationflags=subprocess.CREATE_NO_WINDOW)
    deadline=time.time()+40
    while time.time()<deadline:
        try:
            current=api('/api/resources')
            if any(r['id']==saved['id'] for r in current):break
        except Exception:time.sleep(.2)
    else:raise AssertionError('Frozen application did not restart')
    restored=next(r for r in current if r['id']==saved['id'])
    assert restored['payload']['cut_settings']==none and restored['payload']['pages'][0]['persian_digits']
    checks.append('file-specific cuts and Persian digits survive a real process restart')
    workbook=load_workbook(source);assert workbook['Status']['B2'].value=='OK' and workbook['Status']['B3'].value=='OK';workbook.close()
    assert len(api(status_url+'/history'))==2 and any(r['id']==bundle['id'] for r in api('/api/standalone'))
    assert len(api('/api/web-form-reports'))==4 and public_post('print',{'Code':'123','Date':'1403/12/30'})['id']==failed['id']
    with public.open(public_url+'/rows') as response:assert json.load(response)['rows'][0]['values']['Code']=='Changed'
    with public.open(public_url) as response:assert json.load(response)['options']==preferences
    checks.append('original statuses, backups, native bundles and replay-safe web forms survive a real process restart')
    assert source_api('/source/records?sheet=Second')['records'][0]['ok']
    assert source_api('/source-ok',{'key':source_second['key'],'ok':False})['ok'] is False
    checks.append('frozen attached-source manual OK survives restart and can be cleared')
    headers['X-CSRF-Token']=api('/api/bootstrap')['csrf']
    assert api('/api/web-forms/'+source_form['id'],method='DELETE')['ok']
    assert all(f['id']!=source_form['id'] for f in api('/api/web-forms'))
    try:source_api('/source');raise AssertionError('Deleted form still published')
    except urllib.error.HTTPError as error:assert error.code==404
    assert len(api('/api/web-form-reports'))==4
    checks.append('frozen web form deletion revokes its link and retains historical reports')

finally:
    subprocess.run([str(app),'--data-dir',str(data),'--stop'],creationflags=subprocess.CREATE_NO_WINDOW,timeout=20)
    process.wait(timeout=20)
report={'passed':True,'checks':checks}
(root/'verification'/'package-update.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
