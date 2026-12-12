import time
import pytest
from fastapi.testclient import TestClient
from labelstudio.app import create_app
from labelstudio.models import Document,Label,Element
from labelstudio.web_forms import WebForm,values_for,prepared_document
from labelstudio.render import render_label
from labelstudio.store import PASSWORDS

@pytest.fixture
def context(tmp_path,monkeypatch):
    app=create_app(tmp_path);store=app.state.store
    with TestClient(app) as admin:
        boot=admin.get('/api/bootstrap').json();admin.headers.update({'X-Studio-Request':'1','X-CSRF-Token':boot['csrf']})
        data=dict(name='Cable form',document=Document(pages=[Label(elements=[Element(text='{@prefix:Code}{Code}',y=4)])]).model_dump(),fields=[dict(key='Code',label='Code',prefix='CAB-')],pages=[dict(lines=1,overflow='auto')])
        result=admin.post('/api/web-forms',json=data);assert result.status_code==200,result.text
        item=result.json()
        original=app.state.jobs.create
        def simulated(user,request,settings):
            request.simulation=True
            return original(user,request,settings)
        monkeypatch.setattr(app.state.jobs,'create',simulated)
        import labelstudio.app as module
        monkeypatch.setattr(module,'printer_status',lambda settings:{'state':'reachable','printers':[{'name':settings.printer,'supported':True}]})
        yield app,store,admin,item,data

def guest(context):
    app,store,admin,item,data=context
    client=TestClient(app);info=client.get('/api/forms-public/'+item['token']).json()
    client.headers.update({'X-Studio-Request':'1','X-CSRF-Token':info['csrf'],'X-Form-Identity':info['history_key']})
    return client,'/api/forms-public/'+item['token']

def test_public_preview_multipage_print_replay_and_reporting(context):
    app,store,admin,item,data=context;c,url=guest(context)
    payload={'values':{'Code':'123'},'request_id':'a'*32}
    preview=c.post(url+'/preview',json=payload);assert preview.status_code==200,preview.text
    assert len(preview.json()['pages'])==1
    first=c.post(url+'/print',json=payload);assert first.status_code==200,first.text
    again=c.post(url+'/print',json=payload);assert again.json()==first.json()
    assert first.json()['job'] and not first.json()['error']
    reports=admin.get('/api/web-form-reports').json();assert len(reports)==1 and reports[0]['username']=='Public'
    other,_=guest(context);assert other.get(url+'/result/'+first.json()['id']).status_code==404
    assert c.post(url+'/print',json={'values':{'Code':'1'},'request_id':'bad'}).status_code==422

def test_login_gate_is_independent_of_global_auth_and_hidden_status(context):
    app,store,admin,item,data=context
    with store.connect() as db:db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',('operator','operator',PASSWORDS.hash('password123'),'user','{}',0,time.time()))
    data.update(login_required=True,show_status=False)
    assert admin.put('/api/web-forms/'+item['id'],json=data).status_code==200
    c,url=guest(context)
    assert c.post(url+'/print',json={'values':{'Code':'1'},'request_id':'b'*32}).status_code==401
    assert c.post(url+'/login',json={'username':'operator','password':'password123'}).status_code==200
    assert c.get(url+'/printer').status_code==403
    response=c.post(url+'/print',json={'values':{'Code':'1'},'request_id':'b'*32});assert response.status_code==200,response.text
    assert admin.get('/api/web-form-reports').json()[0]['username']=='operator'

def test_public_cannot_manage_or_override_template_and_csrf_required(context):
    app,store,admin,item,data=context;c,url=guest(context)
    c.headers['X-CSRF-Token']='bad';assert c.post(url+'/print',json={'values':{'Code':'1'},'request_id':'c'*32}).status_code==403
    c,url=guest(context);assert c.post(url+'/preview',json={'values':{'Other':'1'},'request_id':'c'*32}).status_code==422
    # Admin management remains inaccessible from a network client, even when auth is off.
    store.save_settings(store.settings().model_copy(update={'web_forms_lan':True}))
    with TestClient(app,client=('192.168.10.5',3000)) as remote:
        assert remote.get('/api/bootstrap').status_code==403
        assert remote.get('/').status_code==403
        assert remote.get('/f/'+item['token']).status_code==200
        assert remote.get('/static/app.js').status_code==403

def test_revoked_disabled_links_and_failed_attempts_are_reported(context,monkeypatch):
    app,store,admin,item,data=context;c,url=guest(context)
    monkeypatch.setattr(app.state.jobs,'create',lambda *args:(_ for _ in ()).throw(ValueError('Private printer detail')))
    result=c.post(url+'/print',json={'values':{'Code':'1'},'request_id':'d'*32}).json()
    assert result['error']=='PRINT_FAILED' and 'Private' not in str(result)
    assert admin.get('/api/web-form-reports').json()[0]['error']=='Private printer detail'
    assert admin.post('/api/web-forms/'+item['id']+'/rotate',json={}).status_code==200
    assert c.get(url).status_code==404

@pytest.mark.parametrize('kind,value,valid',[
 ('number','۰۰۱۲',True),('number','12a',False),('text','A12',True),('text','a\nb',False),
 ('date','2024-02-29',True),('date','2025-02-29',False),('jalali','1403/12/30',True),('jalali','1402/12/30',False),
 ('time','23:59:59',True),('time','24:00:00',False),('time','12:30',False)])
def test_field_validation(kind,value,valid):
    form=WebForm(name='F',document=Document(),fields=[dict(key='V',label='V',type=kind)],pages=[{}])
    if valid:assert values_for(form,{'V':value})['V']
    else:
        with pytest.raises(ValueError):values_for(form,{'V':value})

@pytest.mark.parametrize('policy',['auto','shrink','shrink_auto','clip'])
def test_overflow_modes_render_without_changing_original(policy):
    original=Document(pages=[Label(length=40,auto_length=False,elements=[Element(text='{V}',y=4,h=12,size=12)])])
    form=WebForm(name='F',document=original,fields=[dict(key='V',label='V')],pages=[dict(overflow=policy)])
    doc=prepared_document(form);image,meta=render_label(doc.pages[0],{'V':'123456789012'},lambda *args:None)
    assert image.width>0 and original.pages[0].elements[0].size==12
    if policy in ('shrink','clip'):assert meta['length_mm']==40


def test_multiple_pages_actor_report_and_hidden_metadata(context):
    app,store,admin,item,data=context
    data['document']['pages']*=2;data['pages']=[dict(lines=1,overflow='auto'),dict(lines=1,overflow='clip')]
    assert admin.put('/api/web-forms/'+item['id'],json=data).status_code==200
    c,url=guest(context);body={'values':{'Code':'123'},'request_id':'e'*32}
    assert len(c.post(url+'/preview',json=body).json()['pages'])==2
    result=c.post(url+'/print',json=body).json();assert result['job']
    reports=admin.get('/api/reports').json();assert next(r for r in reports if r['id']=='web-public')['jobs']==1
    body['values']['Code']='different';assert c.post(url+'/print',json=body).status_code==409
    data['login_required']=True;admin.put('/api/web-forms/'+item['id'],json=data)
    assert c.get(url).json()['fields']==[]
    assert c.post(url+'/print',content='x'*65537).status_code==413

def test_reserved_request_after_crash_is_not_queued_again(context):
    app,store,admin,item,data=context;c,url=guest(context)
    import hashlib,json
    body={'values':{'Code':'123'},'request_id':'f'*32};raw=c.cookies.get('form_visitor')
    with store.connect() as db:db.execute('INSERT INTO form_prints VALUES(?,?,?,?,?,?,?,?,?,?)',('reserved',item['id'],raw,None,'Public','f'*32,None,None,time.time(),hashlib.sha256(json.dumps(body['values'],sort_keys=True,ensure_ascii=False).encode()).hexdigest()))
    result=c.post(url+'/print',json=body).json();assert result['uncertain'] and result['job'] is None
    assert admin.get('/api/jobs').json()==[]


@pytest.mark.parametrize('value,valid',[('12:00:00 AM',True),('12:00:00 PM',True),('01:30:45 PM',True),('00:10:00 AM',False),('13:00:00 PM',False),('11:00:00',False)])
def test_twelve_hour_validation(value,valid):
    form=WebForm(name='T',document=Document(),fields=[dict(key='T',label='Time',type='time',time_format='12')],pages=[{}])
    if valid:assert values_for(form,{'T':value})['T']==value
    else:
        with pytest.raises(ValueError):values_for(form,{'T':value})

def test_history_guest_isolation_schema_and_time_format_conversion(context):
    app,store,admin,item,data=context
    data['fields']=[{'key':'T','label':'Time','type':'time','time_format':'24'}]
    admin.put('/api/web-forms/'+item['id'],json=data)
    c,url=guest(context);body={'values':{'T':'00:12:34'},'request_id':'a'*32}
    assert c.post(url+'/values',json=body).status_code==200
    assert c.get(url).json()['last_values']=={'T':'00:12:34'}
    other,_=guest(context);assert other.get(url).json()['last_values']=={}
    data['fields'][0]['time_format']='12';admin.put('/api/web-forms/'+item['id'],json=data)
    assert c.get(url).json()['last_values']=={'T':'12:12:34 AM'}
    data['fields'][0]['type']='date';admin.put('/api/web-forms/'+item['id'],json=data)
    assert c.get(url).json()['last_values']=={}

def test_history_authentication_scope_and_csrf(context):
    app,store,admin,item,data=context;c,url=guest(context)
    c.post(url+'/values',json={'values':{'Code':'guest'},'request_id':'a'*32})
    with store.connect() as db:db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',('op','op',PASSWORDS.hash('password123'),'user','{}',0,time.time()))
    assert c.post(url+'/login',json={'username':'op','password':'password123'}).status_code==200
    assert c.get(url).json()['last_values']=={}
    assert c.post(url+'/values',json={'values':{'Code':'wrong-account'},'request_id':'a'*32}).status_code==409
    c.headers['X-Form-Identity']=c.get(url).json()['history_key']
    c.post(url+'/values',json={'values':{'Code':'operator'},'request_id':'a'*32})
    other,_=guest(context);other.post(url+'/login',json={'username':'op','password':'password123'})
    assert other.get(url).json()['last_values']=={'Code':'operator'}
    other.headers['X-CSRF-Token']='bad';assert other.post(url+'/values',json={'values':{'Code':'evil'},'request_id':'a'*32}).status_code==403

def test_user_options_permissions_persistence_preview_and_print(context,monkeypatch):
    app,store,admin,item,data=context;c,url=guest(context)
    body={'values':{'Code':'123'},'options':{'font_size':9.5,'bold':True,'underline':True,'copies':3},'request_id':'1'*32}
    assert c.post(url+'/values',json=body).status_code==422
    assert c.post(url+'/print',json=body).status_code==422
    data.update(allow_font_size=True,allow_bold=True,allow_underline=True,allow_copies=True,max_copies=5)
    assert admin.put('/api/web-forms/'+item['id'],json=data).status_code==200
    assert c.post(url+'/values',json=body).status_code==200
    assert c.get(url).json()['options']==body['options']
    other,_=guest(context);assert other.get(url).json()['options']['copies']==1
    assert c.post(url+'/preview',json=body).status_code==200
    captured=[];create=app.state.jobs.create
    def capture(user,request,settings):captured.append(request.model_copy(deep=True));return create(user,request,settings)
    monkeypatch.setattr(app.state.jobs,'create',capture)
    first=c.post(url+'/print',json=body);assert first.status_code==200,first.text
    assert captured[0].file_copies==3 and captured[0].copies==1
    element=captured[0].documents[0].pages[0].elements[0]
    assert element.size==9.5 and element.bold and element.underline
    assert c.post(url+'/print',json=body).json()==first.json() and len(captured)==1
    body['options']['copies']=2;assert c.post(url+'/print',json=body).status_code==409
    original=admin.get('/api/web-forms').json()[0]['form']['document']['pages'][0]['elements'][0]
    assert original['size']==12 and not original['bold'] and not original['underline']
    data.update(allow_bold=False,max_copies=2);admin.put('/api/web-forms/'+item['id'],json=data)
    info=c.get(url).json();assert 'bold' not in info['options'] and info['options']['copies']==1
    body['request_id']='2'*32;assert c.post(url+'/print',json=body).status_code==422

@pytest.mark.parametrize('options',[{'copies':0},{'copies':1001},{'copies':1.5},{'copies':True},{'font_size':2},{'font_size':97},{'bold':'false'},{'printer':'Other'}])
def test_user_options_reject_invalid_or_uncontrolled_settings(context,options):
    c,url=guest(context)
    assert c.post(url+'/preview',json={'values':{'Code':'x'},'options':options,'request_id':'3'*32}).status_code==422

def test_user_preferences_follow_authenticated_account_and_identity_guard(context):
    app,store,admin,item,data=context
    data.update(allow_bold=True);admin.put('/api/web-forms/'+item['id'],json=data)
    c,url=guest(context);body={'values':{'Code':'x'},'options':{'bold':True},'request_id':'4'*32}
    assert c.post(url+'/values',json=body).status_code==200
    with store.connect() as db:db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',('prefs','prefs',PASSWORDS.hash('password123'),'user','{}',0,time.time()))
    c.post(url+'/login',json={'username':'prefs','password':'password123'})
    assert c.get(url).json()['options']['bold'] is False
    assert c.post(url+'/values',json=body).status_code==409
    c.headers['X-Form-Identity']=c.get(url).json()['history_key']
    assert c.post(url+'/values',json=body).status_code==200
    other,_=guest(context);other.post(url+'/login',json={'username':'prefs','password':'password123'})
    assert other.get(url).json()['options']=={'bold':True}

def test_live_status_rechecks_without_page_reload_and_never_uses_browser_cache(tmp_path,monkeypatch):
    import labelstudio.app as module
    state={'state':'reachable'};calls=[]
    def probe(settings):calls.append(1);return dict(state)
    monkeypatch.setattr(module,'printer_status',probe)
    app=create_app(tmp_path)
    with TestClient(app) as c:
        boot=c.get('/api/bootstrap').json();c.headers.update({'X-Studio-Request':'1','X-CSRF-Token':boot['csrf']})
        data=dict(name='Live',document=Document().model_dump(),fields=[dict(key='V',label='V')],pages=[{}])
        item=c.post('/api/web-forms',json=data).json();url='/api/forms-public/'+item['token']+'/printer'
        first=c.get(url);assert first.json()['state']=='reachable' and 'no-store' in first.headers['cache-control']
        assert c.get(url).json()==first.json() and len(calls)==1
        state['state']='offline';time.sleep(2.05)
        assert c.get(url).json()['state']=='offline' and len(calls)==2

def rows_enabled(context,**extra):
    app,store,admin,item,data=context
    data.update(show_saved_rows=True,allow_save_rows=True,allow_manage_rows=True,**extra)
    assert admin.put('/api/web-forms/'+item['id'],json=data).status_code==200
    return guest(context)

def test_shared_rows_save_once_rename_edit_print_and_delete(context,monkeypatch):
    app,store,admin,item,data=context;c,url=rows_enabled(context)
    body={'values':{'Code':'123'},'request_id':'6'*32,'save_row':True}
    first=c.post(url+'/print',json=body);assert first.status_code==200,first.text
    assert c.post(url+'/print',json=body).json()==first.json()
    rows=c.get(url+'/rows').json()['rows'];assert len(rows)==1 and rows[0]['name']=='1'
    ident=rows[0]['id'];other,_=guest(context)
    assert other.get(url+'/rows').json()['rows'][0]['id']==ident
    assert other.post(url+'/rows/'+ident+'/rename',json={'name':'Rack A'}).status_code==200
    assert other.post(url+'/rows/'+ident+'/edit',json={'values':{'Code':'456'},'request_id':'7'*32}).status_code==200
    captured=[];create=app.state.jobs.create
    def capture(user,request,settings):captured.append(request.model_copy(deep=True));return create(user,request,settings)
    monkeypatch.setattr(app.state.jobs,'create',capture)
    replay={'values':{},'saved_row_id':ident,'request_id':'8'*32}
    result=other.post(url+'/print',json=replay);assert result.status_code==200,result.text
    assert captured[0].records[0]['Code']=='456' and len(other.get(url+'/rows').json()['rows'])==1
    assert other.post(url+'/print',json=replay).json()==result.json() and len(captured)==1
    assert other.post(url+'/rows/'+ident+'/delete',json={}).status_code==200
    assert c.get(url+'/rows').json()['rows']==[]
    body['request_id']='9'*32;c.post(url+'/print',json=body)
    assert c.get(url+'/rows').json()['rows'][0]['name']=='2'

def test_saved_rows_display_create_and_manage_permissions_are_independent(context):
    app,store,admin,item,data=context;c,url=guest(context)
    body={'values':{'Code':'123'},'request_id':'1'*32,'save_row':True}
    assert c.get(url+'/rows').status_code==403 and c.post(url+'/print',json=body).status_code==403
    c,url=rows_enabled(context);c.post(url+'/print',json=body);ident=c.get(url+'/rows').json()['rows'][0]['id']
    data.update(allow_save_rows=False,allow_manage_rows=False);admin.put('/api/web-forms/'+item['id'],json=data)
    assert c.get(url).json()['row_permissions']=={'view':True,'create':False,'manage':False}
    assert c.post(url+'/print',json={**body,'request_id':'2'*32}).status_code==403
    for action,value in [('rename',{'name':'bad'}),('edit',{'values':{'Code':'evil'},'request_id':'3'*32}),('delete',{})]:
        assert c.post(url+'/rows/'+ident+'/'+action,json=value).status_code==403
    assert c.post(url+'/print',json={'values':{},'saved_row_id':ident,'request_id':'4'*32}).status_code==200
    data.update(show_saved_rows=False,allow_save_rows=True);admin.put('/api/web-forms/'+item['id'],json=data)
    assert c.get(url+'/rows').status_code==403
    assert c.post(url+'/print',json={**body,'request_id':'5'*32}).status_code==200

def test_saved_rows_scope_form_isolation_and_csrf(context):
    app,store,admin,item,data=context;c,url=rows_enabled(context,saved_rows_scope='personal')
    c.post(url+'/print',json={'values':{'Code':'PRIVATE'},'request_id':'a'*32,'save_row':True})
    ident=c.get(url+'/rows').json()['rows'][0]['id'];other,_=guest(context)
    assert other.get(url+'/rows').json()['rows']==[]
    assert other.post(url+'/rows/'+ident+'/delete',json={}).status_code==404
    c.headers['X-CSRF-Token']='bad';assert c.post(url+'/rows/'+ident+'/delete',json={}).status_code==403
    data['saved_rows_scope']='shared';admin.put('/api/web-forms/'+item['id'],json=data)
    assert other.get(url+'/rows').json()['rows']==[]
    # Enabling shared mode does not expose rows originally stored privately.
    item2=admin.post('/api/web-forms',json=data).json()
    assert other.get('/api/forms-public/'+item2['token']+'/rows').json()['rows']==[]

def test_saved_rows_schema_conversion_and_untrusted_print_overrides(context):
    app,store,admin,item,data=context
    data['fields']=[{'key':'T','label':'Time','type':'time','time_format':'24'}]
    c,url=rows_enabled(context)
    c.post(url+'/print',json={'values':{'T':'23:10:20'},'request_id':'a'*32,'save_row':True})
    ident=c.get(url+'/rows').json()['rows'][0]['id']
    for extra in [{'values':{'T':'evil'}},{'save_row':True},{'options':{'copies':2}}]:
        assert c.post(url+'/print',json={'values':{},'saved_row_id':ident,'request_id':'b'*32,**extra}).status_code==422
    data['fields'][0]['time_format']='12';admin.put('/api/web-forms/'+item['id'],json=data)
    assert c.get(url+'/rows').json()['rows'][0]['values']['T']=='11:10:20 PM'
    data['fields'].append({'key':'New','label':'New','required':True});admin.put('/api/web-forms/'+item['id'],json=data)
    assert c.get(url+'/rows').json()['rows'][0]['valid'] is False
    assert c.post(url+'/print',json={'values':{},'saved_row_id':ident,'request_id':'c'*32}).status_code==422
    assert c.post(url+'/rows/'+ident+'/edit',json={'values':{'T':'11:10:20 PM','New':'fixed'},'request_id':'d'*32}).status_code==200
    assert c.get(url+'/rows').json()['rows'][0]['valid'] is True

def test_saved_rows_opt_out_and_account_context(context):
    app,store,admin,item,data=context;c,url=rows_enabled(context)
    body={'values':{'Code':'123'},'request_id':'a'*32}
    assert c.post(url+'/print',json=body).status_code==200
    assert c.get(url+'/rows').json()['rows']==[]
    body.update(save_row=True,request_id='b'*32);c.post(url+'/print',json=body)
    ident=c.get(url+'/rows').json()['rows'][0]['id']
    with store.connect() as db:db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?)',('rows','rows',PASSWORDS.hash('password123'),'user','{}',0,time.time()))
    c.post(url+'/login',json={'username':'rows','password':'password123'})
    assert c.post(url+'/rows/'+ident+'/rename',json={'name':'wrong context'}).status_code==409
    assert c.post(url+'/print',json={**body,'request_id':'c'*32}).status_code==409
    assert c.post(url+'/print',json={'values':{},'saved_row_id':ident,'request_id':'d'*32}).status_code==409
    c.headers['X-Form-Identity']=c.get(url).json()['history_key']
    assert c.post(url+'/rows/'+ident+'/rename',json={'name':'right context'}).status_code==200

def test_saved_rows_pagination_is_bounded_and_stable(context):
    from labelstudio.form_rows import SavedRows
    app,store,admin,item,data=context;c,url=rows_enabled(context)
    item['form']=WebForm.model_validate(data);saved=SavedRows(store)
    with store.connect() as db:
        for n in range(52):saved.reserve(db,item,'shared',{'Code':str(n)},{},'seed-'+str(n))
    first=c.get(url+'/rows').json();assert len(first['rows'])==50 and first['next']==3
    second=c.get(url+'/rows?before='+str(first['next'])).json();assert [r['number'] for r in second['rows']]==[2,1] and second['next'] is None
    assert c.get(url+'/rows?before=-1').status_code==422
