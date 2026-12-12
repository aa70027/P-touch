"""Scoped saved input rows for shared print forms; never a source of printer settings."""
import json
import secrets
import time

from fastapi import HTTPException, Query, Request
from pydantic import BaseModel, Field


class RowName(BaseModel):
    name: str = Field(min_length=1, max_length=150)


class SavedRows:
    def __init__(self, store):
        self.store = store
        with store.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS form_row_numbers(form_id TEXT,scope TEXT,number INTEGER NOT NULL,PRIMARY KEY(form_id,scope));
                CREATE TABLE IF NOT EXISTS form_saved_rows(id TEXT PRIMARY KEY,form_id TEXT NOT NULL,scope TEXT NOT NULL,number INTEGER NOT NULL,name TEXT NOT NULL,data TEXT NOT NULL,created REAL NOT NULL,updated REAL NOT NULL,print_id TEXT UNIQUE NOT NULL,deleted INTEGER NOT NULL DEFAULT 0,UNIQUE(form_id,scope,number));
                CREATE INDEX IF NOT EXISTS form_saved_rows_list ON form_saved_rows(form_id,scope,deleted,number);
            ''')

    @staticmethod
    def permissions(form):
        return {'view':form.show_saved_rows,'create':form.allow_save_rows,'manage':form.show_saved_rows and form.allow_manage_rows}

    @staticmethod
    def scope(form, personal):
        # Changing visibility does not silently expose previously private rows.
        return 'shared' if form.saved_rows_scope == 'shared' else personal

    @staticmethod
    def packed(form, values, options):
        return json.dumps({'values':values,'options':options,'fields':{f.key:{'type':f.type,'time_format':f.time_format} for f in form.fields}},ensure_ascii=False)

    def reserve(self, db, item, scope, values, options, print_id):
        existing=db.execute('SELECT id FROM form_saved_rows WHERE print_id=?',(print_id,)).fetchone()
        if existing:return existing['id']
        db.execute('INSERT INTO form_row_numbers VALUES(?,?,1) ON CONFLICT(form_id,scope) DO UPDATE SET number=number+1',(item['id'],scope))
        number=db.execute('SELECT number FROM form_row_numbers WHERE form_id=? AND scope=?',(item['id'],scope)).fetchone()['number']
        ident=secrets.token_hex(16);now=time.time()
        db.execute('INSERT INTO form_saved_rows VALUES(?,?,?,?,?,?,?,?,?,0)',(ident,item['id'],scope,number,str(number),self.packed(item['form'],values,options),now,now,print_id))
        return ident

    def get(self, item, scope, ident):
        with self.store.connect() as db:
            row=db.execute('SELECT * FROM form_saved_rows WHERE id=? AND form_id=? AND scope=? AND deleted=0',(ident,item['id'],scope)).fetchone()
        if not row:raise KeyError('SAVED_ROW_NOT_FOUND')
        return dict(row)

    @staticmethod
    def adapted(form, data):
        from .web_forms import FormOptions, allowed_options, checked_options, format_time, values_for
        values={};valid=True
        for field in form.fields:
            old=data['fields'].get(field.key,{})
            value=data['values'].get(field.key,'') if old.get('type')==field.type else ''
            try:
                if value and field.type=='time':value=format_time(value,old.get('time_format','24'),field.time_format)
                partial=form.model_copy(update={'fields':[field.model_copy(update={'required':False})]})
                values[field.key]=values_for(partial,{field.key:value})[field.key]
            except ValueError:values[field.key]='';valid=False
        try:values_for(form,values)
        except ValueError:valid=False
        options={}
        for key,value in data.get('options',{}).items():
            if key not in allowed_options(form):continue
            try:options.update(checked_options(form,FormOptions(**{key:value})))
            except ValueError:pass
        return values,options,valid

    def output(self, item, row):
        values,options,valid=self.adapted(item['form'],json.loads(row['data']))
        return {key:row[key] for key in ('id','number','name','created','updated')}|{'values':values,'options':options,'valid':valid}

    def register(self, app, public, personal_scope, identity):
        def access(token, request, mutate=False):
            item,v,user,owner=public(token,request,mutate)
            if not item['form'].show_saved_rows:raise HTTPException(403,'SAVED_ROWS_HIDDEN')
            if mutate:
                import hmac
                if not hmac.compare_digest(request.headers.get('x-form-identity',''),identity(item,v,user)):raise HTTPException(409,'FORM_ACCOUNT_CHANGED_RELOAD')
                if not item['form'].allow_manage_rows:raise HTTPException(403,'SAVED_ROWS_READ_ONLY')
            return item,self.scope(item['form'],personal_scope(v,user)),user

        @app.get('/api/forms-public/{token}/rows')
        def listing(token:str,request:Request,before:int|None=Query(None,ge=1)):
            item,scope,_=access(token,request)
            with self.store.connect() as db:
                rows=db.execute('SELECT * FROM form_saved_rows WHERE form_id=? AND scope=? AND deleted=0'+(' AND number<?' if before else '')+' ORDER BY number DESC LIMIT 51',(item['id'],scope,*([before] if before else []))).fetchall()
            return JSONResponseNoCache({'rows':[self.output(item,dict(row)) for row in rows[:50]],'next':rows[49]['number'] if len(rows)>50 else None})

        @app.post('/api/forms-public/{token}/rows/{ident}/{action}')
        def change(token:str,ident:str,action:str,value:dict,request:Request):
            from .web_forms import Submission, checked_options, values_for
            item,scope,user=access(token,request,True)
            with app.state.operations:
                self.get(item,scope,ident)
                with self.store.connect() as db:
                    if action=='rename':
                        name=RowName.model_validate(value).name.strip()
                        if not name or any(ord(c)<32 for c in name):raise ValueError('SAVED_ROW_NAME_INVALID')
                        db.execute('UPDATE form_saved_rows SET name=?,updated=? WHERE id=?',(name,time.time(),ident))
                    elif action=='edit':
                        submission=Submission.model_validate(value)
                        values_for(item['form'],submission.values);options=checked_options(item['form'],submission.options)
                        db.execute('UPDATE form_saved_rows SET data=?,updated=? WHERE id=?',(self.packed(item['form'],submission.values,options),time.time(),ident))
                    elif action=='delete':db.execute('UPDATE form_saved_rows SET deleted=1,updated=? WHERE id=?',(time.time(),ident))
                    else:raise KeyError('ACTION_NOT_FOUND')
            self.store.audit(user['id'] if user else None,'web_form.row.'+action,ident)
            return {'ok':True}


def JSONResponseNoCache(value):
    from fastapi.responses import JSONResponse
    return JSONResponse(value,headers={'Cache-Control':'no-store'})
