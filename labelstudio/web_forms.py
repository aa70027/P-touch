"""Published print forms. Only administrators choose templates or printer settings."""
import base64
import datetime
import hashlib
import hmac
import json
import re
import secrets
import socket
import time
import threading
from typing import Literal
from fastapi import Depends, Request, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field, model_validator, ConfigDict, StrictBool
from .models import Document, PrintRequest
from .render import render_label, png_bytes

class FormField(BaseModel):
    key:str=Field(pattern=r'^[A-Za-z][A-Za-z0-9_]{0,49}$')
    label:str=Field(min_length=1,max_length=150)
    type:Literal['number','text','jalali','date','time']='text'
    prefix:str=Field('',max_length=150)
    time_format:Literal['24','12']='24'
    required:bool=True
    max_length:int=Field(100,ge=1,le=500)

class PagePolicy(BaseModel):
    lines:int=Field(1,ge=1,le=3)
    mapping:str=Field('',max_length=1600)
    overflow:Literal['auto','shrink','shrink_auto','clip']='auto'

class FormSource(BaseModel):
    model_config=ConfigDict(extra='forbid')
    resource:str=Field(min_length=1,max_length=100)
    sheets:list[str]|None=Field(None,min_length=1,max_length=100)
    mapping:dict[str,str]=Field(default_factory=dict,max_length=30)
    per_sheet:dict[str,dict[str,str]]=Field(default_factory=dict,max_length=100)
    encoding:str=Field('utf-8-sig',max_length=40)
    delimiter:str|None=Field(None,min_length=1,max_length=1)

class WebForm(BaseModel):
    name:str=Field(min_length=1,max_length=150)
    document:Document
    fields:list[FormField]=Field(min_length=1,max_length=30)
    pages:list[PagePolicy]=Field(min_length=1,max_length=20)
    enabled:bool=True
    login_required:bool=False
    show_status:bool=True
    allow_font_size:bool=False
    allow_bold:bool=False
    allow_underline:bool=False
    allow_copies:bool=False
    max_copies:int=Field(100,ge=1,le=1000)
    show_saved_rows:bool=False
    allow_save_rows:bool=False
    allow_manage_rows:bool=False
    saved_rows_scope:Literal['personal','shared']='shared'
    language:Literal['fa','en','ar']='fa'
    source:FormSource|None=None
    @model_validator(mode='after')
    def valid(self):
        if len(set(f.key for f in self.fields))!=len(self.fields):raise ValueError('DUPLICATE_FIELD_KEY')
        if len(self.pages)!=len(self.document.pages):raise ValueError('PAGE_POLICIES_MISMATCH')
        if self.source:
            allowed={f.key for f in self.fields}
            for mapping in [self.source.mapping,*self.source.per_sheet.values()]:
                if len(mapping)>30 or set(mapping)-allowed or any(len(value)>500 for value in mapping.values()):raise ValueError('INVALID_SOURCE_FIELD_MAPPING')
        for policy in self.pages:
            if policy.mapping:
                keys=[key.strip() for key in policy.mapping.split(',')]
                if len(keys)!=policy.lines or any(key not in {f.key for f in self.fields} for key in keys):raise ValueError('INVALID_LINE_FIELD_MAPPING')
        return self

class FormOptions(BaseModel):
    model_config=ConfigDict(extra='forbid')
    font_size:float|None=Field(None,ge=3,le=96,allow_inf_nan=False,strict=True)
    bold:StrictBool|None=None
    underline:StrictBool|None=None
    copies:int|None=Field(None,ge=1,le=1000,strict=True)

class Submission(BaseModel):
    values:dict[str,str]
    request_id:str=Field(pattern=r'^[a-f0-9]{32}$')
    options:FormOptions=Field(default_factory=FormOptions)
    save_row:StrictBool=False
    saved_row_id:str|None=Field(None,pattern=r'^[a-f0-9]{32}$')
    source_record:str|None=Field(None,pattern=r'^[a-f0-9]{64}$')

def allowed_options(form):
    return {key for key in ('font_size','bold','underline','copies') if getattr(form,'allow_'+key)}

def checked_options(form,options):
    data=options.model_dump(exclude_none=True)
    if set(data)-allowed_options(form):raise ValueError('FORM_OPTION_NOT_ALLOWED')
    if data.get('copies',1)>form.max_copies:raise ValueError('FORM_COPIES_LIMIT')
    return data

def submission_hash(value):
    options=value.options.model_dump(exclude_none=True)
    # Keep replay compatibility for requests created before print options existed.
    data={'values':value.values,'options':options} if options or value.save_row or value.saved_row_id or value.source_record else value.values
    if value.save_row:data['save_row']=True
    if value.saved_row_id:data['saved_row_id']=value.saved_row_id
    if value.source_record:data['source_record']=value.source_record
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

DIGITS=str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩','01234567890123456789')
def format_time(value,source,target):
    value=value.translate(DIGITS).strip().upper()
    pattern=r'([01]\d|2[0-3]):([0-5]\d):([0-5]\d)' if source=='24' else r'(0[1-9]|1[0-2]):([0-5]\d):([0-5]\d) (AM|PM)'
    match=re.fullmatch(pattern,value)
    if not match:raise ValueError('FIELD_TIME_INVALID')
    h,m,s=map(int,match.groups()[:3])
    if source=='12':h=h%12+(12 if match.group(4)=='PM' else 0)
    return f'{h:02}:{m:02}:{s:02}' if target=='24' else f'{h%12 or 12:02}:{m:02}:{s:02} '+('PM' if h>=12 else 'AM')

def values_for(form,values):
    if set(values)-{f.key for f in form.fields}:raise ValueError('UNKNOWN_FORM_FIELD')
    row={}
    for field in form.fields:
        value=values.get(field.key,'').strip()
        if field.required and not value:raise ValueError('FIELD_REQUIRED:'+field.key)
        if len(value)>field.max_length or any(ord(c)<32 for c in value):raise ValueError('FIELD_INVALID:'+field.key)
        value=value.translate(DIGITS) if field.type!='text' else value
        if value:
            if field.type=='number' and not re.fullmatch(r'[0-9]+',value):raise ValueError('FIELD_NUMBERS_ONLY:'+field.key)
            if field.type in ('jalali','date'):
                if not re.fullmatch(r'\d{4}[-/]\d{2}[-/]\d{2}',value):raise ValueError('FIELD_DATE_INVALID:'+field.key)
                y,m,d=map(int,re.split('[-/]',value))
                try:
                    if field.type=='jalali':
                        from .calendar_date import validate_persian
                        validate_persian(y,m,d)
                    else:datetime.date(y,m,d)
                except ValueError:raise ValueError('FIELD_DATE_INVALID:'+field.key)
                value=f'{y:04}/{m:02}/{d:02}' if field.type=='jalali' else f'{y:04}-{m:02}-{d:02}'
            if field.type=='time':value=format_time(value,field.time_format,field.time_format)
        row[field.key]=value
        row['@prefix:'+field.key]=field.prefix
    return row

def prepared_document(form,options=None):
    doc=form.document.model_copy(deep=True)
    for page,policy in zip(doc.pages,form.pages):
        page.repeat=1
        page.auto_length=policy.overflow in ('auto','shrink_auto')
        for element in page.elements:
            if element.type!='text':continue
            for key,setting in (options or {}).items():
                if key!='copies':setattr(element,'size' if key=='font_size' else key,setting)
            element.overflow='shrink' if policy.overflow in ('shrink','shrink_auto') else 'clip' if policy.overflow=='clip' else 'error'
            if not page.auto_length and element.rotation==0:
                element.w=max(.1,min(element.w or 1000,page.length-max(2,page.margin_before)-max(2,page.margin_after)-element.x))
            elif page.auto_length:element.w=0
    return doc

def register_web_forms(app,store,admin,assets_for,print_job,printer_status,root,source_data):
    secret_file=store.root/'form-key.bin'
    try:
        with secret_file.open('xb') as file:file.write(secrets.token_bytes(32))
    except FileExistsError:pass
    secret=secret_file.read_bytes()
    if len(secret)!=32:raise ValueError('FORM_KEY_INVALID')
    limits={}
    status_lock=threading.Lock()
    status_cache={}
    with store.connect() as db:db.execute('INSERT OR IGNORE INTO users VALUES(?,?,?,?,?,?,?)',('web-public','Public (web forms)',None,'user','{}',0,time.time()))
    with store.connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS form_last_values(form_id TEXT NOT NULL,scope TEXT NOT NULL,data TEXT NOT NULL,PRIMARY KEY(form_id,scope));
        CREATE TABLE IF NOT EXISTS form_preferences(form_id TEXT NOT NULL,scope TEXT NOT NULL,data TEXT NOT NULL,PRIMARY KEY(form_id,scope));
        CREATE TABLE IF NOT EXISTS web_forms(id TEXT PRIMARY KEY,token TEXT UNIQUE NOT NULL,owner TEXT NOT NULL,data TEXT NOT NULL,updated REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS form_prints(id TEXT PRIMARY KEY,form_id TEXT NOT NULL,visitor TEXT NOT NULL,actor TEXT,username TEXT NOT NULL,request_id TEXT NOT NULL,job TEXT,error TEXT,created REAL NOT NULL,UNIQUE(form_id,visitor,request_id));
        ''')
    with store.connect() as db:
        if 'input_hash' not in {r['name'] for r in db.execute('PRAGMA table_info(form_prints)')}:db.execute("ALTER TABLE form_prints ADD COLUMN input_hash TEXT NOT NULL DEFAULT ''")
        if 'deleted' not in {r['name'] for r in db.execute('PRAGMA table_info(web_forms)')}:db.execute('ALTER TABLE web_forms ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0')
    def load(ident,token=False):
        with store.connect() as db:row=db.execute('SELECT * FROM web_forms WHERE '+('token' if token else 'id')+'=? AND deleted=0',(ident,)).fetchone()
        if not row:raise KeyError('FORM_NOT_FOUND')
        row=dict(row);row['form']=WebForm.model_validate_json(row['data']);return row
    def visitor(request):
        raw=request.cookies.get('form_visitor','');parts=raw.split('.')
        if len(parts)==2 and re.fullmatch('[a-f0-9]{32}',parts[0]) and hmac.compare_digest(parts[1],hmac.new(secret,parts[0].encode(),hashlib.sha256).hexdigest()):return raw
        ident=secrets.token_hex(16);return ident+'.'+hmac.new(secret,ident.encode(),hashlib.sha256).hexdigest()
    def csrf(v,token):return hmac.new(secret,(v+token).encode(),hashlib.sha256).hexdigest()
    def public(token,request,mutate=False):
        item=load(token,True)
        if not item['form'].enabled:raise KeyError('FORM_DISABLED')
        v=visitor(request)
        if mutate:
            draft=request.url.path.endswith(('/values','/source-ok'))
            key=(request.client.host if request.client else 'local')+(':draft' if draft else ':action');now=time.time()
            for stale in list(limits):
                if not limits[stale] or limits[stale][-1]<now-60:limits.pop(stale,None)
            attempts=[t for t in limits.get(key,[]) if t>now-60]
            if len(attempts)>=(120 if draft else 30) or len(limits)>4096:raise HTTPException(429,'FORM_RATE_LIMIT')
            limits[key]=attempts+[now]
        if mutate and not hmac.compare_digest(request.headers.get('x-csrf-token',''),csrf(v,token)):raise HTTPException(403,'CSRF_REQUIRED')
        session=store.session(request.cookies.get('studio_session',''));user=session[0] if session else None
        if item['form'].login_required and not user:raise HTTPException(401,'LOGIN_REQUIRED')
        owner=store.user(item['owner'])
        if not owner or owner['disabled']:raise KeyError('FORM_DISABLED')
        return item,v,user,owner
    def scope(v,user):return 'user:'+user['id'] if user else 'guest:'+hashlib.sha256(v.encode()).hexdigest()
    def identity(item,v,user):return hmac.new(secret,(item['id']+scope(v,user)).encode(),hashlib.sha256).hexdigest()
    from .form_rows import SavedRows
    saved_rows=SavedRows(store)
    saved_rows.register(app,public,scope,identity)
    from .form_source import FormSourceService
    sources=FormSourceService(store,source_data,secret)
    sources.register(app,admin,public,identity)
    def history(item,v,user):
        with store.connect() as db:record=db.execute('SELECT data FROM form_last_values WHERE form_id=? AND scope=?',(item['id'],scope(v,user))).fetchone()
        saved=json.loads(record['data']) if record else {};result={}
        for field in item['form'].fields:
            old=saved.get(field.key)
            if not old or old['type']!=field.type:continue
            value=old['value']
            try:
                if value and field.type=='time':value=format_time(value,old.get('time_format','24'),field.time_format)
                partial=item['form'].model_copy(update={'fields':[field.model_copy(update={'required':False})]})
                result[field.key]=values_for(partial,{field.key:value})[field.key]
            except ValueError:pass
        return result
    def preferences(item,v,user):
        with store.connect() as db:record=db.execute('SELECT data FROM form_preferences WHERE form_id=? AND scope=?',(item['id'],scope(v,user))).fetchone()
        saved=json.loads(record['data']) if record else {}
        result={}
        for key in allowed_options(item['form']):
            if key not in saved:continue
            try:result.update(checked_options(item['form'],FormOptions(**{key:saved[key]})))
            except ValueError:pass
        return result
    @app.post('/api/forms-public/{token}/values')
    def save_values(token:str,value:Submission,request:Request):
        item,v,user,_=public(token,request,True)
        if not hmac.compare_digest(request.headers.get('x-form-identity',''),identity(item,v,user)):raise HTTPException(409,'FORM_ACCOUNT_CHANGED_RELOAD')
        if set(value.values)-{f.key for f in item['form'].fields}:raise ValueError('UNKNOWN_FORM_FIELD')
        options=checked_options(item['form'],value.options)
        with app.state.operations:
            with store.connect() as db:
                old=db.execute('SELECT data FROM form_last_values WHERE form_id=? AND scope=?',(item['id'],scope(v,user))).fetchone()
                data=json.loads(old['data']) if old else {}
                for field in item['form'].fields:
                    if field.key not in value.values:continue
                    partial=item['form'].model_copy(update={'fields':[field.model_copy(update={'required':False})]})
                    try:valid=values_for(partial,{field.key:value.values[field.key]})[field.key]
                    except ValueError:continue
                    data[field.key]={'value':valid,'type':field.type,'time_format':field.time_format}
                db.execute('INSERT INTO form_last_values VALUES(?,?,?) ON CONFLICT(form_id,scope) DO UPDATE SET data=excluded.data',(item['id'],scope(v,user),json.dumps(data,ensure_ascii=False)))
                old_options=db.execute('SELECT data FROM form_preferences WHERE form_id=? AND scope=?',(item['id'],scope(v,user))).fetchone()
                settings=json.loads(old_options['data']) if old_options else {}
                settings.update(options)
                db.execute('INSERT INTO form_preferences VALUES(?,?,?) ON CONFLICT(form_id,scope) DO UPDATE SET data=excluded.data',(item['id'],scope(v,user),json.dumps(settings)))
        return {'saved':True}
    def output(item):return {'id':item['id'],'token':item['token'],'form':item['form'].model_dump(),'path':'/f/'+item['token']}
    @app.get('/api/web-form-network')
    def network(request:Request,user=Depends(admin)):
        addresses=socket.gethostbyname_ex(socket.gethostname())[2]
        return {'enabled':store.settings().web_forms_lan,'urls':['http://'+ip+':'+str(request.url.port or 80) for ip in addresses if not ip.startswith('127.')]}
    @app.post('/api/web-form-network')
    def set_network(value:dict,user=Depends(admin)):
        settings=store.settings().model_copy(update={'web_forms_lan':bool(value.get('enabled'))});store.save_settings(settings)
        return {'restart_required':True}
    @app.get('/api/web-forms')
    def listing(user=Depends(admin)):
        with store.connect() as db:rows=db.execute('SELECT id FROM web_forms WHERE deleted=0 ORDER BY updated DESC').fetchall()
        return [output(load(row['id'])) for row in rows]
    @app.post('/api/web-forms')
    def create(value:WebForm,user=Depends(admin)):
        sources.validate(value,user)
        ident=secrets.token_hex(16)
        with store.connect() as db:db.execute('INSERT INTO web_forms(id,token,owner,data,updated) VALUES(?,?,?,?,?)',(ident,secrets.token_urlsafe(24),user['id'],value.model_dump_json(),time.time()))
        store.audit(user['id'],'web_form.create',ident);return output(load(ident))
    @app.put('/api/web-forms/{ident}')
    def update(ident:str,value:WebForm,user=Depends(admin)):
        item=load(ident);sources.validate(value,store.user(item['owner']))
        with store.connect() as db:db.execute('UPDATE web_forms SET data=?,updated=? WHERE id=?',(value.model_dump_json(),time.time(),ident))
        store.audit(user['id'],'web_form.update',ident);return output(load(ident))
    @app.delete('/api/web-forms/{ident}')
    def delete(ident:str,user=Depends(admin)):
        with app.state.operations:
            load(ident)
            with store.connect() as db:db.execute('UPDATE web_forms SET deleted=1,updated=? WHERE id=?',(time.time(),ident))
        store.audit(user['id'],'web_form.delete',ident)
        return {'ok':True}
    @app.post('/api/web-forms/{ident}/rotate')
    def rotate(ident:str,user=Depends(admin)):
        load(ident)
        with store.connect() as db:db.execute('UPDATE web_forms SET token=? WHERE id=?',(secrets.token_urlsafe(24),ident))
        return output(load(ident))
    @app.get('/api/web-form-reports')
    def reports(user=Depends(admin)):
        with store.connect() as db:rows=db.execute("SELECT p.id,p.form_id,p.username,p.created,COALESCE(p.error,j.error) AS error,p.job,f.data,COALESCE(j.state,CASE WHEN p.error IS NULL THEN 'unknown' ELSE 'failed' END) AS state,j.sent,j.simulated,j.confirmed,j.total FROM form_prints p LEFT JOIN web_forms f ON f.id=p.form_id LEFT JOIN jobs j ON j.id=p.job ORDER BY p.created DESC LIMIT 1000").fetchall()
        return [{k:v for k,v in dict(r).items() if k!='data'}|{'form_name':json.loads(r['data'])['name'] if r['data'] else ''} for r in rows]
    @app.get('/f/{token}')
    def page(token:str):
        if not load(token,True)['form'].enabled:raise KeyError('FORM_DISABLED')
        return FileResponse(root/'web/form.html')
    @app.get('/api/forms-public/{token}')
    def bootstrap(token:str,request:Request):
        item=load(token,True);form=item['form']
        if not form.enabled:raise KeyError('FORM_DISABLED')
        v=visitor(request);session=store.session(request.cookies.get('studio_session',''));user=session[0] if session else None
        response=JSONResponse(dict(name=form.name,fields=[f.model_dump() for f in form.fields] if not form.login_required or user else [],language=form.language,show_status=form.show_status,login_required=form.login_required,authenticated=bool(user),history_key=identity(item,v,user),last_values=history(item,v,user) if not form.login_required or user else {},csrf=csrf(v,token)))
        visible=not form.login_required or user
        first=next((e for p in form.document.pages for e in p.elements if e.type=='text'),None)
        defaults={'font_size':first.size if first else 12,'bold':first.bold if first else False,'underline':first.underline if first else False,'copies':1}
        body=json.loads(response.body)
        body.update(permissions={key:key in allowed_options(form) for key in defaults} if visible else {},options=({key:defaults[key] for key in allowed_options(form)}|preferences(item,v,user)) if visible else {},max_copies=form.max_copies if visible else 1)
        body['row_permissions']=saved_rows.permissions(form) if visible else {'view':False,'create':False,'manage':False}
        body['has_source']=bool(visible and form.source)
        response=JSONResponse(body)
        response.set_cookie('form_visitor',v,httponly=True,samesite='strict',secure=request.url.scheme=='https',max_age=31536000)
        response.headers['Cache-Control']='no-store';return response
    @app.post('/api/forms-public/{token}/login')
    def login(token:str,value:dict,request:Request):
        load(token,True);v=visitor(request)
        if not hmac.compare_digest(request.headers.get('x-csrf-token',''),csrf(v,token)):raise HTTPException(403,'CSRF_REQUIRED')
        key=request.client.host if request.client else 'local';attempts=[t for t in app.state.login_attempts.get(key,[]) if t>time.time()-60]
        if len(attempts)>=10:raise HTTPException(429,'LOGIN_RATE_LIMIT')
        result=store.login(str(value.get('username',''))[:200],str(value.get('password',''))[:1024])
        if not result:app.state.login_attempts[key]=attempts+[time.time()];raise HTTPException(401,'INVALID_CREDENTIALS')
        token_cookie,_,_=result;response=JSONResponse({'ok':True});response.set_cookie('studio_session',token_cookie,httponly=True,samesite='strict',secure=request.url.scheme=='https',max_age=43200);return response
    @app.get('/api/forms-public/{token}/printer')
    def printer(token:str,request:Request):
        item,*_=public(token,request)
        if not item['form'].show_status:raise HTTPException(403,'STATUS_HIDDEN')
        settings=store.settings();key=settings.model_dump_json()
        # Share a short probe result across visitors and never overlap device probes.
        with status_lock:
            if status_cache.get('key')!=key or time.monotonic()-status_cache.get('at',0)>=2:
                state=printer_status(settings)
                status_cache.update(key=key,at=time.monotonic(),result={'state':state['state'],'checked_at':time.time()})
            result=dict(status_cache['result'])
        return JSONResponse(result,headers={'Cache-Control':'no-store, max-age=0'})
    @app.post('/api/forms-public/{token}/{action}')
    def submit(token:str,action:str,value:Submission,request:Request):
        item,v,user,owner=public(token,request,True);form=item['form'];print_values=value.values
        if (value.save_row or value.saved_row_id or value.source_record) and not hmac.compare_digest(request.headers.get('x-form-identity',''),identity(item,v,user)):
            raise HTTPException(409,'FORM_ACCOUNT_CHANGED_RELOAD')
        if action=='print':
            with store.connect() as db:old=db.execute('SELECT * FROM form_prints WHERE form_id=? AND visitor=? AND request_id=?',(item['id'],v,value.request_id)).fetchone()
            if old:
                if old['input_hash']!=submission_hash(value):raise HTTPException(409,'REQUEST_ID_REUSED_WITH_DIFFERENT_VALUES')
                return {'id':old['id'],'job':old['job'],'error':'PRINT_FAILED' if old['error'] else None,'uncertain':not old['job'] and not old['error']}
        if value.save_row:
            if not form.allow_save_rows:raise HTTPException(403,'SAVED_ROWS_CREATE_DISABLED')
            if value.saved_row_id:raise ValueError('SAVED_ROW_REPRINT_CANNOT_CREATE_COPY')
        if value.source_record:
            if value.saved_row_id or value.values:raise ValueError('SOURCE_PRINT_USES_SOURCE_VALUES')
            print_values=sources.resolve(item,owner,value.source_record)
            options=checked_options(form,value.options)
        elif value.saved_row_id:
            if not form.show_saved_rows:raise HTTPException(403,'SAVED_ROWS_HIDDEN')
            if value.values or value.options.model_dump(exclude_none=True):raise ValueError('SAVED_ROW_PRINT_USES_STORED_VALUES')
            saved=saved_rows.get(item,saved_rows.scope(form,scope(v,user)),value.saved_row_id)
            print_values,options,valid=saved_rows.adapted(form,json.loads(saved['data']))
            if not valid:raise ValueError('SAVED_ROW_NEEDS_EDIT')
        else:options=checked_options(form,value.options)
        row=values_for(form,print_values);doc=prepared_document(form,options)
        if action=='preview':
            previews=[]
            for page in doc.pages:
                from .formulas import apply_rules
                image,meta=render_label(page,apply_rules(row,doc.rules,doc.variables),assets_for(owner));previews.append({'image':'data:image/png;base64,'+base64.b64encode(png_bytes(image)).decode(),**meta})
            return {'pages':previews}
        if action!='print':raise KeyError('ACTION_NOT_FOUND')
        with app.state.operations:
            current=load(item['id'])
            if current['form']!=form:raise HTTPException(409,'FORM_CHANGED_RELOAD')
            with store.connect() as db:
                old=db.execute('SELECT * FROM form_prints WHERE form_id=? AND visitor=? AND request_id=?',(item['id'],v,value.request_id)).fetchone()
                if old:
                    if old['input_hash']!=submission_hash(value):raise HTTPException(409,'REQUEST_ID_REUSED_WITH_DIFFERENT_VALUES')
                    return {'id':old['id'],'job':old['job'],'error':'PRINT_FAILED' if old['error'] else None,'uncertain':not old['job'] and not old['error']}
                if db.execute('SELECT count(*) FROM form_prints WHERE visitor=? AND created>?',(v,time.time()-60)).fetchone()[0]>=10:raise HTTPException(429,'PRINT_RATE_LIMIT')
            ident=secrets.token_hex(16);job=None;error=None
            input_hash=submission_hash(value)
            with store.connect() as db:
                db.execute('INSERT INTO form_prints VALUES(?,?,?,?,?,?,?,?,?,?)',(ident,item['id'],v,user['id'] if user else None,user['username'] if user else 'Public',value.request_id,None,None,time.time(),input_hash))
                if value.save_row:saved_rows.reserve(db,item,saved_rows.scope(form,scope(v,user)),print_values,options,ident)
            try:job=print_job(PrintRequest(documents=[doc],records=[row],file_copies=options.get('copies',1)),owner)['id']
            except (ValueError,HTTPException) as exc:error=str(exc)
            with store.connect() as db:db.execute('UPDATE form_prints SET job=?,error=? WHERE id=?',(job,error,ident))
            store.audit(user['id'] if user else None,'web_form.print',ident)
            return {'id':ident,'job':job,'error':'PRINT_FAILED' if error else None,'uncertain':False}
    @app.get('/api/forms-public/{token}/result/{ident}')
    def result(token:str,ident:str,request:Request):
        item,v,*_=public(token,request)
        with store.connect() as db:
            row=db.execute('SELECT p.error,j.state,j.sent,j.total,j.confirmed FROM form_prints p LEFT JOIN jobs j ON p.job=j.id WHERE p.id=? AND p.form_id=? AND p.visitor=?',(ident,item['id'],v)).fetchone()
        if not row:raise KeyError('RESULT_NOT_FOUND')
        state=dict(row)
        state['error']='PRINT_FAILED' if state['error'] else None
        state['terminal']=state['state'] in ('submitted','simulated','failed','interrupted','cancelled') or bool(state['error'])
        return state
