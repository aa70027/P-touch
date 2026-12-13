"""Published source rows: owner-authorized files, server-side selection and shared OK marks."""
import hashlib
import hmac
import json
import math
from pathlib import Path
import re
import threading
import time

from fastapi import Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictBool


class SourceMark(BaseModel):
    key:str=Field(pattern=r'^[a-f0-9]{64}$')
    ok:StrictBool


def natural_key(value):
    from .web_forms import DIGITS
    text=str(value).translate(DIGITS).casefold()[:2000]
    try:
        number=float(text)
        if math.isfinite(number):return (0,number)
    except ValueError:pass
    return (1,tuple((1,int(part)) if part.isdigit() and len(part)<40 else (0,part) for part in re.split(r'(\d+)',text)))


class FormSourceService:
    def __init__(self,store,source_data,secret):
        self.store,self.source_data,self.secret=store,source_data,secret
        self.lock=threading.RLock();self.cache={}
        with store.connect() as db:db.execute('CREATE TABLE IF NOT EXISTS form_source_marks(form_id TEXT,binding TEXT,row_key TEXT,ok INTEGER NOT NULL,updated REAL NOT NULL,PRIMARY KEY(form_id,binding,row_key))')

    @staticmethod
    def binding(source):
        return hashlib.sha256(json.dumps(source.model_dump(),sort_keys=True,ensure_ascii=False).encode()).hexdigest()

    def signature(self,source,user):
        item=self.store.resource(source.resource,user)
        if item['kind']!='source':raise ValueError('INVALID_SOURCE')
        path=Path(item['payload']['linked_path']) if item['payload'].get('linked_path') else self.store.root/'assets'/item['payload']['file']
        stat=path.stat()
        return item,(str(path),stat.st_mtime_ns,stat.st_size,item['updated'])

    def read(self,source,user):
        item,before=self.signature(source,user)
        data=self.source_data(source.resource,user,sheets=source.sheets,encoding=source.encoding,delimiter=source.delimiter)
        if source.sheets is None and data['sheets']:
            data=self.source_data(source.resource,user,sheets=data['sheets'],encoding=source.encoding,delimiter=source.delimiter)
        _,after=self.signature(source,user)
        if before!=after:raise ValueError('SOURCE_CHANGED_DURING_READ')
        return item,data,before

    def validate(self,form,user):
        if form.source:self.read(form.source,user)

    @staticmethod
    def groups(data):
        names=data.get('selected_sheets') or [''];groups={name:[] for name in names}
        for row in data['records']:groups[row['_sheet'] if data['sheets'] else ''].append(row)
        columns={name:[column for column in data.get('sheet_columns',{}).get(name,data['columns']) if column!='_sheet'] for name in names}
        return groups,columns

    def snapshot(self,item,owner,force=False):
        source=item['form'].source
        if not source:raise HTTPException(404,'FORM_SOURCE_UNAVAILABLE')
        resource,signature=self.signature(source,owner);binding=self.binding(source)
        key=(item['id'],owner['id'],binding,signature)
        with self.lock:
            now=time.monotonic()
            for old in list(self.cache):
                if now-self.cache[old]['at']>30:self.cache.pop(old)
            cached=self.cache.get(key)
            if cached and not force and now-cached['at']<2:return cached
            resource,data,signature=self.read(source,owner)
            key=(item['id'],owner['id'],binding,signature)
            groups,columns=self.groups(data);by_key={};sheets={}
            for name,rows in groups.items():
                numbered=[];duplicates={}
                for index,row in enumerate(rows):
                    meaningful={k:v for k,v in row.items() if k!='_sheet' and v is not None and v!=''}
                    fingerprint=hashlib.sha256(json.dumps(meaningful,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
                    occurrence=duplicates.get(fingerprint,0);duplicates[fingerprint]=occurrence+1
                    row_key=hmac.new(self.secret,json.dumps([item['id'],binding,name,fingerprint,occurrence],ensure_ascii=False).encode(),hashlib.sha256).hexdigest()
                    record={'key':row_key,'number':index+1,'values':row,'sheet':name}
                    numbered.append(record);by_key[row_key]=record
                # Ignore entirely empty formatting columns in the public table.
                shown=[c for c in columns[name] if not rows or any(row.get(c) is not None and row.get(c)!='' for row in rows)]
                sheets[name]={'rows':numbered,'columns':shown}
            result={'at':time.monotonic(),'binding':binding,'sheets':sheets,'by_key':by_key,'name':resource['name']}
            if len(self.cache)>=2:self.cache.pop(next(iter(self.cache)))
            self.cache[key]=result
            return result

    def public_snapshot(self,item,owner,force=False):
        try:return self.snapshot(item,owner,force)
        except HTTPException:raise
        except Exception as exc:
            self.store.logger.warning('Form source unavailable form=%s type=%s',item['id'],type(exc).__name__)
            raise HTTPException(409,'FORM_SOURCE_UNAVAILABLE') from None

    @staticmethod
    def mapped(form,record):
        from .web_forms import format_time,values_for
        mapping=form.source.mapping|form.source.per_sheet.get(record['sheet'],{})
        values={}
        for field in form.fields:
            raw=record['values'].get(mapping.get(field.key,field.key),'')
            if isinstance(raw,float) and raw.is_integer():raw=int(raw)
            value='' if raw is None else str(raw)
            if field.type=='date' and 'T' in value:value=value.split('T')[0]
            if field.type=='time' and value:
                try:value=format_time(value,'12' if value.strip().upper().endswith((' AM',' PM')) else '24',field.time_format)
                except ValueError:pass
            values[field.key]=value
        values_for(form,values)
        return values

    def resolve(self,item,owner,key):
        snap=self.public_snapshot(item,owner,True);record=snap['by_key'].get(key)
        if not record:raise HTTPException(409,'FORM_SOURCE_ROW_CHANGED')
        return self.mapped(item['form'],record)

    def register(self,app,admin,public,identity):
        from .web_forms import FormSource

        @app.post('/api/web-form-source')
        def inspect_source(value:FormSource,user=Depends(admin)):
            resource,data,_=self.read(value,user);groups,columns=self.groups(data)
            return {'name':resource['name'],'sheets':data['sheets'],'selected':data.get('selected_sheets',[]),'columns':data['columns'],'sheet_columns':columns,'counts':{key:len(rows) for key,rows in groups.items()}}

        @app.get('/api/forms-public/{token}/source')
        def metadata(token:str,request:Request):
            item,_,_,owner=public(token,request);snap=self.public_snapshot(item,owner)
            return JSONResponse({'name':snap['name'],'sheets':[{'name':name,'count':len(sheet['rows']),'columns':sheet['columns']} for name,sheet in snap['sheets'].items()]},headers={'Cache-Control':'no-store'})

        @app.get('/api/forms-public/{token}/source/records')
        def records(token:str,request:Request,sheet:str='',sort:str|None=None,order:str=Query('asc',pattern='^(asc|desc)$'),page:int=Query(1,ge=1,le=2000)):
            item,_,_,owner=public(token,request);snap=self.public_snapshot(item,owner)
            if sheet not in snap['sheets']:raise HTTPException(404,'FORM_SOURCE_SHEET_NOT_PUBLISHED')
            group=snap['sheets'][sheet];rows=group['rows'];columns=group['columns']
            if sort is not None:
                if sort not in columns:raise ValueError('FORM_SOURCE_SORT_COLUMN_INVALID')
                present=[r for r in rows if r['values'].get(sort) is not None and r['values'].get(sort)!='']
                blank=[r for r in rows if r['values'].get(sort) is None or r['values'].get(sort)=='']
                rows=sorted(present,key=lambda r:natural_key(r['values'][sort]),reverse=order=='desc')+blank
            selected=rows[(page-1)*50:page*50];marks={}
            if selected:
                with self.store.connect() as db:
                    marks={r['row_key']:bool(r['ok']) for r in db.execute('SELECT row_key,ok FROM form_source_marks WHERE form_id=? AND binding=? AND row_key IN ('+','.join('?' for r in selected)+')',(item['id'],snap['binding'],*[r['key'] for r in selected]))}
            result=[]
            for record in selected:
                try:self.mapped(item['form'],record);valid=True
                except ValueError:valid=False
                result.append({'key':record['key'],'number':record['number'],'values':{c:record['values'].get(c,'') for c in columns},'ok':marks.get(record['key'],False),'valid':valid})
            return JSONResponse({'records':result,'columns':columns,'total':len(rows),'page':page,'pages':max(1,math.ceil(len(rows)/50))},headers={'Cache-Control':'no-store'})

        @app.post('/api/forms-public/{token}/source-ok')
        def mark(token:str,value:SourceMark,request:Request):
            item,v,user,owner=public(token,request,True)
            if not hmac.compare_digest(request.headers.get('x-form-identity',''),identity(item,v,user)):raise HTTPException(409,'FORM_ACCOUNT_CHANGED_RELOAD')
            snap=self.public_snapshot(item,owner)
            if value.key not in snap['by_key']:raise HTTPException(409,'FORM_SOURCE_ROW_CHANGED')
            with self.store.connect() as db:db.execute('INSERT INTO form_source_marks VALUES(?,?,?,?,?) ON CONFLICT(form_id,binding,row_key) DO UPDATE SET ok=excluded.ok,updated=excluded.updated',(item['id'],snap['binding'],value.key,int(value.ok),time.time()))
            self.store.audit(user['id'] if user else None,'web_form.source.ok',item['id'])
            return {'ok':value.ok}
