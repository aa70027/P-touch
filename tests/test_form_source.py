"""Published workbook records, shared manual marks and deletion authorization."""
import json

import openpyxl
import pytest
from fastapi.testclient import TestClient

from labelstudio.app import create_app
from labelstudio.data import read_data
from labelstudio.models import Document, Element, Label


def workbook(path, rows=None):
    book=openpyxl.Workbook();first=book.active;first.title='Rack A'
    first.append(['Cable','Port'])
    for row in rows or [('A10',10),('A2',2),('A1',1)]:first.append(row)
    second=book.create_sheet('رک B');second.append(['کابل','درگاه']);second.append(['B4',4])
    hidden=book.create_sheet('Private');hidden.append(['Secret']);hidden.append(['unpublished'])
    book.save(path);book.close()


@pytest.fixture
def context(tmp_path,monkeypatch):
    app=create_app(tmp_path/'studio');store=app.state.store
    path=tmp_path/'live.xlsx';workbook(path)
    with TestClient(app) as admin:
        boot=admin.get('/api/bootstrap').json()
        admin.headers.update({'X-Studio-Request':'1','X-CSRF-Token':boot['csrf']})
        user=store.user('local')
        resource=store.save_resource(user,'source','Published workbook',{'linked_path':str(path)})
        data=dict(name='Workbook form',document=Document(pages=[Label(elements=[Element(text='{Code}:{Port}',y=4)])]).model_dump(),
                  fields=[dict(key='Code',label='Code'),dict(key='Port',label='Port',type='number')],pages=[dict(lines=1,overflow='auto')],
                  source=dict(resource=resource['id'],sheets=['Rack A','رک B'],mapping={'Code':'Cable','Port':'Port'},per_sheet={'رک B':{'Code':'کابل','Port':'درگاه'}}),
                  allow_copies=True,show_saved_rows=True,allow_save_rows=True)
        response=admin.post('/api/web-forms',json=data);assert response.status_code==200,response.text
        item=response.json();original=app.state.jobs.create
        def simulate(user,request,settings):
            request.simulation=True
            return original(user,request,settings)
        monkeypatch.setattr(app.state.jobs,'create',simulate)
        import labelstudio.app as module
        monkeypatch.setattr(module,'printer_status',lambda settings:{'state':'reachable','printers':[{'name':settings.printer,'supported':True}]})
        yield app,store,admin,item,data,path,resource


def guest(context):
    app,_,_,item,*_=context;client=TestClient(app);url='/api/forms-public/'+item['token']
    info=client.get(url).json()
    client.headers.update({'X-Studio-Request':'1','X-CSRF-Token':info['csrf'],'X-Form-Identity':info['history_key']})
    return client,url


def records(client,url,sheet='Rack A',**query):
    response=client.get(url+'/source/records',params={'sheet':sheet,**query});assert response.status_code==200,response.text
    return response.json()


def test_published_sheets_sort_mapping_and_no_private_path(context):
    _,_,admin,item,data,path,resource=context;c,url=guest(context)
    info=c.get(url).json();assert info['has_source'] and 'source' not in info
    metadata=c.get(url+'/source').json()
    assert [s['name'] for s in metadata['sheets']]==['Rack A','رک B']
    assert [s['count'] for s in metadata['sheets']]==[3,1]
    assert str(path) not in json.dumps(metadata) and resource['id'] not in json.dumps(metadata)
    assert [r['values']['Port'] for r in records(c,url,sort='Port')['records']]==[1,2,10]
    assert [r['values']['Cable'] for r in records(c,url,sort='Cable',order='desc')['records']]==['A10','A2','A1']
    assert records(c,url,'رک B')['records'][0]['valid']
    assert c.get(url+'/source/records',params={'sheet':'Private'}).status_code==404
    assert c.get(url+'/source/records',params={'sheet':'Rack A','sort':'Secret'}).status_code==422
    metadata=admin.post('/api/web-form-source',json=data['source']).json()
    assert metadata['sheets']==['Rack A','رک B','Private'] and metadata['counts']=={'Rack A':3,'رک B':1}


def test_source_print_uses_server_values_options_and_saved_snapshot(context):
    app,store,admin,item,data,path,resource=context;c,url=guest(context)
    row=records(c,url,'رک B')['records'][0]
    body={'values':{},'options':{'copies':3},'source_record':row['key'],'save_row':True,'request_id':'a'*32}
    first=c.post(url+'/print',json=body);assert first.status_code==200,first.text
    result=first.json();assert result['job'] and not result['error']
    saved=c.get(url+'/rows').json()['rows'];assert len(saved)==1
    assert saved[0]['values']=={'Code':'B4','Port':'4'}
    jobs=admin.get('/api/jobs').json();assert len(jobs)==1 and jobs[0]['total']==3
    # A missing/changed original file must not cause an acknowledged request to queue twice.
    path.unlink()
    assert c.post(url+'/print',json=body).json()==result
    changed=body|{'options':{'copies':4}}
    assert c.post(url+'/print',json=changed).status_code==409
    assert len(admin.get('/api/jobs').json())==1


def test_live_edits_reject_old_record_and_reordering_preserves_manual_marks(context):
    app,store,admin,item,data,path,_=context;c,url=guest(context)
    row=records(c,url)['records'][0]
    assert c.post(url+'/source-ok',json={'key':row['key'],'ok':True}).json()=={'ok':True}
    workbook(path,[('A1',1),('A10',10),('A2',2)])
    moved=next(r for r in records(c,url)['records'] if r['values']['Cable']=='A10')
    assert moved['key']==row['key'] and moved['ok'] and moved['number']==2
    other,otherurl=guest(context)
    assert next(r for r in records(other,otherurl)['records'] if r['key']==row['key'])['ok']
    assert other.post(otherurl+'/source-ok',json={'key':row['key'],'ok':False}).json()=={'ok':False}
    assert not next(r for r in records(c,url)['records'] if r['key']==row['key'])['ok']
    workbook(path,[('A1',1),('changed',10),('A2',2)])
    response=c.post(url+'/print',json={'values':{},'source_record':row['key'],'request_id':'b'*32})
    assert response.status_code==409 and response.json()['detail']=='FORM_SOURCE_ROW_CHANGED'
    assert admin.get('/api/jobs').json()==[]
    assert not any(r['ok'] for r in records(c,url)['records'])


def test_source_security_csrf_identity_schema_and_current_copy_permissions(context):
    _,_,admin,item,data,_,_=context;c,url=guest(context);row=records(c,url)['records'][0]
    body={'key':row['key'],'ok':True}
    assert c.post(url+'/source-ok',json=body,headers={'X-CSRF-Token':'wrong'}).status_code==403
    assert c.post(url+'/source-ok',json=body,headers={'X-Form-Identity':'other'}).status_code==409
    assert c.post(url+'/source-ok',json=body|{'ok':'yes'}).status_code==422
    assert c.post(url+'/source-ok',json=body|{'key':'0'*64}).status_code==409
    payload={'values':{'Code':'tampered','Port':'2'},'source_record':row['key'],'request_id':'c'*32}
    assert c.post(url+'/print',json=payload).status_code==422
    data['allow_copies']=False;assert admin.put('/api/web-forms/'+item['id'],json=data).status_code==200
    payload.update(values={},options={'copies':2})
    assert c.post(url+'/print',json=payload).status_code==422
    data['login_required']=True;assert admin.put('/api/web-forms/'+item['id'],json=data).status_code==200
    assert not c.get(url).json()['has_source']
    assert c.get(url+'/source').status_code==401
    assert c.get(url+'/source/records').status_code==401
    assert c.post(url+'/source-ok',json=body).status_code==401


def test_form_keys_are_isolated_and_deleted_form_link_is_revoked_reports_remain(context):
    _,store,admin,item,data,_,resource=context;c,url=guest(context);row=records(c,url)['records'][0]
    payload={'values':{},'source_record':row['key'],'request_id':'d'*32}
    assert c.post(url+'/print',json=payload).status_code==200
    second=admin.post('/api/web-forms',json=data).json();secondurl='/api/forms-public/'+second['token']
    assert row['key']!=records(c,secondurl)['records'][0]['key']
    assert admin.delete('/api/web-forms/'+item['id']).json()=={'ok':True}
    assert [f['id'] for f in admin.get('/api/web-forms').json()]==[second['id']]
    assert c.get('/f/'+item['token']).status_code==404
    assert c.get(url+'/source').status_code==404
    assert c.post(url+'/print',json=payload).status_code==404
    assert admin.get('/api/web-form-reports').json()[0]['form_name']=='Workbook form'
    assert store.resource(resource['id'],store.user('local'))['kind']=='source'


def test_uploaded_source_all_sheets_pagination_and_invalid_row(context):
    _,store,admin,item,data,path,_=context
    workbook(path,[(f'Cable-{i}',i) for i in range(52)]+[('Bad','not numeric')])
    upload=admin.post('/api/upload?kind=source',files={'file':('source.xlsx',path.read_bytes(),'application/octet-stream')})
    assert upload.status_code==200,upload.text
    data['source']['resource']=upload.json()['id'];data['source']['sheets']=None
    assert admin.put('/api/web-forms/'+item['id'],json=data).status_code==200
    c,url=guest(context);meta=c.get(url+'/source').json();assert len(meta['sheets'])==3
    first=records(c,url);second=records(c,url,page=2)
    assert first['total']==53 and len(first['records'])==50 and len(second['records'])==3
    assert not second['records'][-1]['valid']
    assert not records(c,url,'Private')['records'][0]['valid']
    assert c.get(url+'/source/records',params={'sheet':'Rack A','page':0}).status_code==422


def test_unavailable_source_does_not_expose_path_and_manual_form_still_works(context):
    _,_,admin,item,data,path,_=context;c,url=guest(context);path.unlink()
    response=c.get(url+'/source');assert response.status_code==409
    assert response.json()['detail']=='FORM_SOURCE_UNAVAILABLE' and str(path) not in response.text
    assert c.post(url+'/preview',json={'values':{'Code':'Manual','Port':'1'},'request_id':'e'*32}).status_code==200


def test_excel_selected_sheets_open_once_and_preserve_reserved_column(tmp_path,monkeypatch):
    path=tmp_path/'source.xlsx';workbook(path)
    book=openpyxl.load_workbook(path);book['Rack A'].cell(1,1,'_sheet');book.save(path);book.close()
    original=openpyxl.load_workbook;calls=[]
    def load(*args,**kwargs):calls.append(args[0]);return original(*args,**kwargs)
    monkeypatch.setattr(openpyxl,'load_workbook',load)
    data=read_data(path,sheets=['Rack A','رک B','Rack A'])
    assert len(calls)==1 and len(data['records'])==4
    assert data['records'][0]['_sheet_value']=='A10' and data['records'][0]['_sheet']=='Rack A'
    assert '_sheet_value' in data['sheet_columns']['Rack A']
