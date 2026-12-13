 'use strict';
const root=document.querySelector('#form-root'),token=location.pathname.split('/').pop(),base='/api/forms-public/'+encodeURIComponent(token);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const words={fa:{print:'چاپ لیبل',preview:'پیش‌نمایش',login:'ورود',username:'نام کاربری',password:'رمز عبور',today:'امروز',failed:'چاپ ناموفق بود. تنظیمات یا وضعیت چاپگر را با مدیر بررسی کنید.',sent:'دادهٔ چاپ ارسال شد؛ تکمیل فیزیکی تأیید نشده است.',wait:'در صف چاپ…',retry:'نتیجه ارسال روشن نیست؛ برای پیگیری همان درخواست دوباره دکمه چاپ را بزنید.',required:'همهٔ فیلدهای الزامی را تکمیل و قالب تاریخ/ساعت را بررسی کنید.'},en:{print:'Print labels',preview:'Preview',login:'Login',username:'Username',password:'Password',today:'Today',failed:'Print failed. Contact the administrator.',sent:'Print data submitted; physical completion is unconfirmed.',wait:'Queued…',retry:'Submission result is unknown. Press Print again to check the same request.',required:'Check required fields and date/time formats.'},ar:{print:'طباعة الملصقات',preview:'معاينة',login:'دخول',username:'اسم المستخدم',password:'كلمة المرور',today:'اليوم',failed:'فشلت الطباعة. اتصل بالمسؤول.',sent:'أُرسلت البيانات؛ الاكتمال الفعلي غير مؤكد.',wait:'في قائمة الطباعة…',retry:'النتيجة غير معروفة. اضغط الطباعة مجدداً للتحقق من الطلب نفسه.',required:'تحقق من الحقول والتاريخ والوقت.'}};
const newId=()=>Array.from(crypto.getRandomValues(new Uint8Array(16)),v=>v.toString(16).padStart(2,'0')).join('');
let info,w,requestId=newId(),pending=false,poll,frozenSubmission,checkingPrinter=false,working=false,activeTicket=null,pollingTicket=null;
async function api(path='',data,context=info){const response=await fetch(base+path,{method:data?'POST':'GET',cache:'no-store',headers:{'X-Studio-Request':'1',...(data?{'Content-Type':'application/json','X-CSRF-Token':context.csrf,'X-Form-Identity':context.history_key}:{})},body:data?JSON.stringify(data):undefined});const result=await response.json();if(!response.ok){const error=Error(response.status===401?'LOGIN_REQUIRED':result.error||result.detail||'ERROR');error.status=response.status;throw error;}return result;}
function message(text){document.querySelector('#message').textContent=text;}
const pad=n=>String(n).padStart(2,'0');
function currentFieldValue(field,now=new Date()){
 if(field.type==='date')return `${now.getFullYear()}-${pad(now.getMonth()+1)}-${pad(now.getDate())}`;
 if(field.type==='jalali'){const parts=new Intl.DateTimeFormat('en-u-ca-persian',{year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);return ['year','month','day'].map(k=>parts.find(p=>p.type===k).value).join('/');}
 if(field.type==='time'){const h=now.getHours();return `${pad(field.time_format==='12'?(h%12||12):h)}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`+(field.time_format==='12'?(h>=12?' PM':' AM'):'');}
 return '';
}
function initialFieldValue(field,now=new Date()){return Object.hasOwn(info.last_values||{},field.key)?info.last_values[field.key]:currentFieldValue(field,now);}
function fieldControl(f){const initial=initialFieldValue(f),time=f.type==='time',twelve=time&&f.time_format==='12';const [clock,period]=initial.split(' ');
 return `<label>${esc(f.label)}${f.required?' *':''}<bdi dir="auto">${esc(f.prefix)}</bdi><input dir="${['time','date','jalali','number'].includes(f.type)?'ltr':'auto'}" name="${f.key}" value="${esc(twelve?clock:initial)}" ${f.required?'required':''} maxlength="${f.max_length}" ${f.type==='number'?'inputmode="numeric"':f.type==='date'?'type="date"':time?`placeholder="HH:MM:SS" pattern="${twelve?'(0[1-9]|1[0-2])':'([01][0-9]|2[0-3])'}:[0-5][0-9]:[0-5][0-9]"`:f.type==='jalali'?'placeholder="1405/01/01"':''}>${twelve?`<select name="@period:${f.key}" aria-label="AM/PM"><option ${period==='AM'?'selected':''}>AM</option><option ${period==='PM'?'selected':''}>PM</option></select>`:''}${['jalali','date','time'].includes(f.type)?`<button type="button" data-today="${f.key}">${f.type==='time'?({fa:'اکنون',en:'Now',ar:'الآن'})[info.language]:w.today}</button>`:''}</label>`;
}
const optionWords={fa:{title:'تنظیمات چاپ',font_size:'اندازه فونت (pt)',bold:'ضخیم',underline:'زیرخط‌دار',copies:'تعداد نسخه‌ها'},en:{title:'Print options',font_size:'Font size (pt)',bold:'Bold',underline:'Underline',copies:'Copies'},ar:{title:'إعدادات الطباعة',font_size:'حجم الخط (pt)',bold:'عريض',underline:'تسطير',copies:'عدد النسخ'}};
function preferenceControls(){const labels=optionWords[info.language],controls=Object.keys(info.permissions||{}).filter(key=>info.permissions[key]).map(key=>{const check=['bold','underline'].includes(key),value=info.options[key];return `<label>${labels[key]}<input data-option="${key}" type="${check?'checkbox':'number'}" ${check?(value?'checked':''):`required min="${key==='copies'?1:3}" max="${key==='copies'?info.max_copies:96}" step="${key==='copies'?1:'any'}" value="${esc(value)}"`}></label>`;}).join('');return controls?`<fieldset class="stack"><legend>${labels.title}</legend>${controls}</fieldset>`:'';}
function printOptions(){const result={};for(const node of document.querySelectorAll('#entry [data-option]'))if(info.permissions?.[node.dataset.option])result[node.dataset.option]=node.type==='checkbox'?node.checked:Number(node.value);return result;}
async function refreshPrinter(){if(checkingPrinter||document.hidden||!info?.show_status||(info.login_required&&!info.authenticated))return;const node=document.querySelector('#printer-state');if(!node)return;checkingPrinter=true;try{const state=(await api('/printer')).state;node.className='printer-status '+(['online','reachable'].includes(state)?'online':['offline','error'].includes(state)?'offline':'unknown');node.textContent=({fa:{reachable:'آنلاین',online:'آنلاین',offline:'آفلاین',unknown:'وضعیت تأیید نشده',error:'آفلاین · خطای ارتباط'},en:{reachable:'Online',online:'Online',offline:'Offline',unknown:'Unconfirmed',error:'Offline · connection error'},ar:{reachable:'متصل',online:'متصل',offline:'غير متصل',unknown:'غير مؤكد',error:'غير متصل · خطأ اتصال'}})[info.language][state]||state;}catch{node.className='printer-status offline';node.textContent=({fa:'خطای ارتباط',en:'Connection error',ar:'خطأ اتصال'})[info.language];}finally{checkingPrinter=false;}}

const rowWords={
 fa:{save:'ذخیره مقادیر این فرمان چاپ در جدول',title:'ردیف‌های ذخیره‌شده',name:'نام سطر',edit:'ویرایش مقادیر',rename:'تغییر نام',remove:'حذف',saveChanges:'ذخیره تغییرات',cancel:'انصراف',refresh:'تازه‌سازی جدول',more:'ردیف‌های قدیمی‌تر',empty:'هنوز ردیفی ذخیره نشده است.',changed:'فیلدهای فرم تغییر کرده‌اند؛ سطر را ویرایش کنید.',editing:'ویرایش سطر',check:'پیگیری درخواست قبلی',simulated:'چاپ شبیه‌سازی شد؛ داده‌ای به دستگاه ارسال نشد.',saved:'تغییرات ذخیره شد.',error:'عملیات انجام نشد؛ مجوزها و مقادیر را بررسی و در صورت تغییر حساب صفحه را بازخوانی کنید.'},
 en:{save:'Save this print request’s values in the table',title:'Saved rows',name:'Row name',edit:'Edit values',rename:'Rename',remove:'Delete',saveChanges:'Save changes',cancel:'Cancel',refresh:'Refresh table',more:'Older rows',empty:'No saved rows yet.',changed:'Form fields changed; edit this row first.',editing:'Editing row',check:'Check previous request',simulated:'Simulation completed; nothing was sent to a device.',saved:'Changes saved.',error:'Operation failed. Check permissions and values; reload after switching accounts.'},
 ar:{save:'حفظ قيم أمر الطباعة هذا في الجدول',title:'الصفوف المحفوظة',name:'اسم الصف',edit:'تحرير القيم',rename:'إعادة تسمية',remove:'حذف',saveChanges:'حفظ التعديلات',cancel:'إلغاء',refresh:'تحديث الجدول',more:'صفوف أقدم',empty:'لا توجد صفوف محفوظة.',changed:'تغيرت حقول النموذج؛ حرر الصف أولاً.',editing:'تحرير الصف',check:'متابعة الطلب السابق',simulated:'اكتملت المحاكاة؛ لم تُرسل بيانات للجهاز.',saved:'حُفظت التعديلات.',error:'فشلت العملية. تحقق من الأذونات والقيم وأعد تحميل الصفحة بعد تبديل الحساب.'}
};

const sourceWords={fa:{title:'رکوردهای منبع متصل',refresh:'بازخوانی منبع متصل',sheet:'شیت',count:'رکورد',previous:'قبلی',next:'بعدی',sort:'برای مرتب‌سازی روی عنوان ستون بزنید.',invalid:'اتصال ستون‌ها یا مقادیر این ردیف نیازمند بررسی ادمین است.',error:'منبع داده در دسترس نیست یا تغییر کرده است. دوباره بازخوانی کنید.',changed:'این رکورد در منبع تغییر کرده است؛ فهرست را بازخوانی و دوباره بررسی کنید.',okError:'ذخیره وضعیت OK انجام نشد. دوباره تلاش کنید.',loading:'در حال خواندن منبع…'},en:{title:'Attached source records',refresh:'Reload attached source',sheet:'Sheet',count:'records',previous:'Previous',next:'Next',sort:'Click a column heading to sort.',invalid:'The administrator must review column mapping or values in this row.',error:'The source is unavailable or changed. Reload it.',changed:'This source record changed. Reload and review it before printing.',okError:'Could not save OK status. Try again.',loading:'Reading source…'},ar:{title:'سجلات المصدر المرتبط',refresh:'تحديث المصدر المرتبط',sheet:'الورقة',count:'سجل',previous:'السابق',next:'التالي',sort:'انقر عنوان العمود للترتيب.',invalid:'يلزم أن يراجع المسؤول ربط الأعمدة أو قيم الصف.',error:'المصدر غير متاح أو تغير. أعد تحميله.',changed:'تغير سجل المصدر. أعد تحميله ومراجعته قبل الطباعة.',okError:'تعذر حفظ حالة OK. حاول مجدداً.',loading:'جارٍ قراءة المصدر…'}};
let sourceMeta=null,sourceData=null,sourceSheet='',sourceSort=null,sourceOrder='asc',sourcePage=1,sourceError='',sourceLoading=false,sourceGeneration=0,sourceMetaGeneration=0;
const sourceMarksBusy=new Set(),sw=()=>sourceWords[info.language];
function renderSource(){
 const box=document.querySelector('#source-records');if(!box)return;
 if(!info.has_source){box.innerHTML='';return;}
 const t=sw();box.innerHTML=`<h2>${t.title}</h2><div class="actions"><button type="button" data-source-action="refresh">${t.refresh}</button><span>${esc(sourceMeta?.name||'')}</span></div>${sourceError?`<p class="notice error">${sourceError}</p>`:sourceLoading?`<p role="status">${t.loading}</p>`:sourceMeta?`<div class="layout-tabs" role="tablist" aria-label="${t.sheet}">${sourceMeta.sheets.map(sheet=>`<button type="button" role="tab" aria-selected="${sourceSheet===sheet.name}" class="${sourceSheet===sheet.name?'active':''}" data-source-action="sheet" data-sheet="${esc(sheet.name)}">${esc(sheet.name||sourceMeta.name)} · ${sheet.count}</button>`).join('')}</div>${sourceData?`<p class="hint">${t.sort} · ${sourceData.total} ${t.count}</p><div class="table-wrap"><table><thead><tr><th>#</th><th>OK</th>${sourceData.columns.map(column=>`<th aria-sort="${sourceSort===column?(sourceOrder==='asc'?'ascending':'descending'):'none'}"><button type="button" data-source-action="sort" data-column="${esc(column)}">${esc(column)} ${sourceSort===column?(sourceOrder==='asc'?'↑':'↓'):''}</button></th>`).join('')}<th></th></tr></thead><tbody>${sourceData.records.map(record=>`<tr class="${record.ok?'source-record-ok':''}"><td class="source-cell">${record.number}</td><td><label class="check"><input type="checkbox" data-source-ok="${record.key}" aria-label="OK · ${record.number}" ${record.ok?'checked':''} ${sourceMarksBusy.has(record.key)?'disabled':''}>OK</label></td>${sourceData.columns.map(column=>`<td class="source-cell"><bdi>${esc(record.values[column]??'')}</bdi></td>`).join('')}<td><button type="button" data-source-action="print" data-key="${record.key}" ${record.valid?'':'disabled'}>${w.print}</button>${record.valid?'':`<small>${t.invalid}</small>`}</td></tr>`).join('')}</tbody></table></div><div class="actions"><button type="button" data-source-action="previous" ${sourcePage<=1?'disabled':''}>${t.previous}</button><span>${sourceData.page} / ${sourceData.pages}</span><button type="button" data-source-action="next" ${sourcePage>=sourceData.pages?'disabled':''}>${t.next}</button></div>`:''}`:''}`;
 if(pending)lockEntry(true);
}
async function loadSourceRecords(){
 if(!info.has_source||!sourceMeta)return;const generation=++sourceGeneration;sourceLoading=true;sourceError='';renderSource();
 try{const params=new URLSearchParams({sheet:sourceSheet,page:String(sourcePage),order:sourceOrder});if(sourceSort!==null)params.set('sort',sourceSort);const data=await api('/source/records?'+params);if(generation!==sourceGeneration)return;sourceData=data;}
 catch{if(generation===sourceGeneration)sourceError=sw().error;}
 finally{if(generation===sourceGeneration){sourceLoading=false;renderSource();}}
}
async function loadSource(){
 if(!info.has_source)return;const generation=++sourceMetaGeneration;++sourceGeneration;
 try{const meta=await api('/source');if(generation!==sourceMetaGeneration)return;sourceMeta=meta;if(!sourceMeta.sheets.some(sheet=>sheet.name===sourceSheet))sourceSheet=sourceMeta.sheets[0]?.name||'';const sheet=sourceMeta.sheets.find(sheet=>sheet.name===sourceSheet);if(sourceSort&&!sheet?.columns.includes(sourceSort))sourceSort=null;sourcePage=1;await loadSourceRecords();}
 catch{if(generation===sourceMetaGeneration){sourceLoading=false;sourceError=sw().error;renderSource();}}
}
async function sourceAction(node){
 if(pending)return;switch(node.dataset.sourceAction){
 case'print':await startPrint(null,node.dataset.key);return;
 case'refresh':await loadSource();return;
 case'sheet':sourceSheet=node.dataset.sheet;sourceSort=null;sourceOrder='asc';sourcePage=1;break;
 case'sort':sourceOrder=sourceSort===node.dataset.column&&sourceOrder==='asc'?'desc':'asc';sourceSort=node.dataset.column;sourcePage=1;break;
 case'previous':sourcePage=Math.max(1,sourcePage-1);break;
 case'next':sourcePage++;break;
 default:return;
 }await loadSourceRecords();
}
async function setSourceOK(node){
 const key=node.dataset.sourceOk,record=sourceData?.records.find(row=>row.key===key);if(!record||sourceMarksBusy.has(key)||pending)return;
 const before=record.ok;record.ok=node.checked;sourceMarksBusy.add(key);renderSource();
 try{await api('/source-ok',{key,ok:record.ok});}catch{record.ok=before;message(sw().okError);}
 finally{sourceMarksBusy.delete(key);renderSource();}
}
let savedRows=[],rowsNext=null,editingRow=null,renamingRow=null,saveTimer,saveChain=Promise.resolve();
const rw=()=>rowWords[info.language];
async function saveDraft(){if(pending)return;const data={values:values(),options:printOptions(),request_id:requestId},context={csrf:info.csrf,history_key:info.history_key};saveChain=saveChain.catch(()=>{}).then(()=>api('/values',data,context));await saveChain;}
function values(){const data=Object.fromEntries(new FormData(document.querySelector('#entry')));for(const field of info.fields)if(field.type==='time'&&field.time_format==='12'){const key='@period:'+field.key;data[field.key]=data[field.key]?data[field.key]+' '+data[key]:'';delete data[key];}return data;}
function renderRows(){
 const box=document.querySelector('#saved-rows');if(!box)return;
 if(!info.row_permissions?.view){box.innerHTML='';return;}
 const r=rw(),manage=info.row_permissions.manage;
 box.innerHTML=`<h2>${r.title}</h2><button type="button" data-row-action="refresh">${r.refresh}</button>${savedRows.length?`<div class="table-wrap"><table><thead><tr><th>${r.name}</th>${info.fields.map(f=>`<th>${esc(f.label)}</th>`).join('')}<th></th></tr></thead><tbody>${savedRows.map(row=>`<tr><td>${renamingRow===row.id?`<input data-row-name="${row.id}" aria-label="${r.name}" maxlength="150" required value="${esc(row.name)}"><button type="button" data-row-action="save-name" data-id="${row.id}">${r.saveChanges}</button><button type="button" data-row-action="cancel-name">${r.cancel}</button>`:esc(row.name)}</td>${info.fields.map(f=>`<td><bdi>${esc(row.values[f.key]||'')}</bdi></td>`).join('')}<td><div class="actions"><button type="button" data-row-action="print" data-id="${row.id}" ${row.valid?'':'disabled'}>${w.print}</button>${manage?`<button type="button" data-row-action="edit" data-id="${row.id}">${r.edit}</button><button type="button" data-row-action="rename" data-id="${row.id}">${r.rename}</button><button type="button" data-row-action="delete" data-id="${row.id}">${r.remove}</button>`:''}</div>${row.valid?'':`<small>${r.changed}</small>`}</td></tr>`).join('')}</tbody></table></div>`:`<p>${r.empty}</p>`}${rowsNext?`<button type="button" data-row-action="more">${r.more}</button>`:''}`;
 if(pending)lockEntry(true);
}
async function refreshRows(append=false){if(!info.row_permissions?.view)return;const result=await api('/rows'+(append&&rowsNext?'?before='+rowsNext:''));savedRows=append?[...savedRows,...result.rows]:result.rows;rowsNext=result.next;renderRows();}
function editingBanner(){const box=document.querySelector('#row-edit');if(box)box.innerHTML=editingRow?`<p>${rw().editing}: ${esc(editingRow.name)}</p><button type="button" data-row-action="save-edit">${rw().saveChanges}</button><button type="button" data-row-action="cancel-edit">${rw().cancel}</button>`:'';}
function fillEntry(row){for(const field of info.fields){const node=document.querySelector(`[name="${field.key}"]`),value=row.values[field.key]||'';if(!node)continue;const twelve=field.type==='time'&&field.time_format==='12';node.value=twelve?value.split(' ')[0]:value;if(twelve)document.querySelector(`[name="@period:${field.key}"]`).value=value.split(' ')[1]||'AM';}for(const node of document.querySelectorAll('#entry [data-option]')){const value=row.options[node.dataset.option]??info.options[node.dataset.option];if(node.type==='checkbox')node.checked=!!value;else node.value=value;}requestId=newId();}
function lockEntry(value){for(const node of document.querySelectorAll('#entry input,#entry select,#entry button,#saved-rows button,#source-records button,#source-records input'))node.disabled=value;}
function releasePrint(text){clearTimeout(poll);poll=null;activeTicket=null;pending=false;frozenSubmission=null;requestId=newId();lockEntry(false);renderRows();renderSource();const button=document.querySelector('#print');if(button){button.disabled=false;button.textContent=w.print;}message(text);}
function retryPrint(){message(w.retry);const button=document.querySelector('#print');button.disabled=false;button.textContent=rw().check;}
async function trackJob(ticket){
 if(pollingTicket===ticket)return;clearTimeout(poll);pollingTicket=ticket;
 try{const state=await api('/result/'+ticket);if(activeTicket!==ticket)return;
  if(state.error||['failed','interrupted','cancelled'].includes(state.state)){releasePrint(w.failed);return;}
  if(['submitted','sent','completed','simulated'].includes(state.state)){releasePrint(state.state==='simulated'?rw().simulated:w.sent);return;}
  if(!state.state){retryPrint();return;}
  message(w.wait);poll=setTimeout(()=>trackJob(ticket),1000);
 }catch{if(activeTicket===ticket)retryPrint();}finally{if(pollingTicket===ticket)pollingTicket=null;}
}
async function submitFrozen(){
 try{const result=await api('/print',frozenSubmission);activeTicket=result.id||null;
  await refreshRows().catch(()=>{});
  if(result.error){releasePrint(w.failed);return;}
  if(result.uncertain||!activeTicket){retryPrint();return;}
  message(w.wait);await trackJob(activeTicket);
 }catch(error){if(error.status>=400&&error.status<500){const fromSource=!!frozenSubmission?.source_record;releasePrint(error.message==='FORM_SOURCE_ROW_CHANGED'?sw().changed:error.message==='FORM_SOURCE_UNAVAILABLE'?sw().error:rw().error);await refreshRows().catch(()=>{});if(fromSource)await loadSource();}else retryPrint();}
}
async function startPrint(savedId=null,sourceKey=null){
 if(working)return;working=true;
 try{
  if(pending){document.querySelector('#print').disabled=true;if(activeTicket)await trackJob(activeTicket);else await submitFrozen();return;}
  const form=document.querySelector('#entry');if(!savedId&&!sourceKey&&!form.reportValidity())return;
  clearTimeout(saveTimer);
  const draft=savedId?Promise.resolve():saveDraft().catch(()=>{});
  frozenSubmission=savedId?{values:{},options:{},saved_row_id:savedId,save_row:false,request_id:newId()}:sourceKey?{values:{},options:printOptions(),source_record:sourceKey,save_row:!!document.querySelector('#save-row')?.checked,request_id:newId()}:{values:values(),options:printOptions(),save_row:!!document.querySelector('#save-row')?.checked,request_id:requestId};
  pending=true;lockEntry(true);message(w.wait);await draft;await submitFrozen();
 }finally{working=false;}
}
async function rowAction(node){
 if(pending)return;const action=node.dataset.rowAction,id=node.dataset.id,row=savedRows.find(row=>row.id===id);
 if(action==='print'){await startPrint(id);return;}
 if(action==='refresh'||action==='more'){await refreshRows(action==='more');return;}
 if(action==='rename'){renamingRow=id;renderRows();return;}
 if(action==='cancel-name'){renamingRow=null;renderRows();return;}
 if(action==='edit'){editingRow=row;fillEntry(row);editingBanner();document.querySelector('#entry').scrollIntoView({block:'start',behavior:'smooth'});return;}
 if(action==='cancel-edit'){editingRow=null;editingBanner();return;}
 if(action==='save-name'){const name=document.querySelector(`[data-row-name="${id}"]`).value.trim();if(!name)return;await api('/rows/'+id+'/rename',{name});renamingRow=null;}
 if(action==='save-edit'){if(!editingRow||!document.querySelector('#entry').reportValidity())return;await api('/rows/'+editingRow.id+'/edit',{values:values(),options:printOptions(),request_id:newId()});editingRow=null;editingBanner();}
 if(action==='delete'){await api('/rows/'+id+'/delete',{});if(editingRow?.id===id){editingRow=null;editingBanner();}}
 await refreshRows();message(rw().saved);
}
async function boot(){
 info=await api();w=words[info.language];document.documentElement.lang=info.language;document.documentElement.dir=info.language==='en'?'ltr':'rtl';document.title=info.name;
 root.innerHTML=`<h1>${esc(info.name)}</h1><p id="printer-state" role="status"></p>${info.login_required&&!info.authenticated?`<form id="login" class="stack"><label>${w.username}<input name="username" autocomplete="username" required></label><label>${w.password}<input type="password" name="password" autocomplete="current-password" required></label><button>${w.login}</button></form>`:`<form id="entry" class="stack"><div class="public-fields">${info.fields.map(fieldControl).join('')}</div>${preferenceControls()}${info.row_permissions?.create?`<label class="check"><input type="checkbox" id="save-row">${rw().save}</label>`:''}<div id="row-edit"></div><div class="actions"><button type="button" id="preview">${w.preview}</button><button class="primary" id="print">${w.print}</button></div></form><div id="previews"></div>`}<p id="message" role="status" aria-live="polite"></p><section id="saved-rows"></section><section id="source-records"></section><p class="hint">Amir Rahimi · Free MIT · <a href="https://github.com/aa70027/P-touch" target="_blank" rel="noreferrer">GitHub</a></p>`;
 await Promise.all([refreshPrinter(),refreshRows(),loadSource()]);
}
root.addEventListener('input',event=>{if(!pending&&event.target.closest('#entry')){requestId=newId();clearTimeout(saveTimer);saveTimer=setTimeout(()=>saveDraft().catch(()=>{}),600);}});
root.addEventListener('change',event=>{if(event.target.dataset.sourceOk!==undefined){setSourceOK(event.target);return;}if(!pending&&event.target.closest('#entry')){requestId=newId();clearTimeout(saveTimer);saveDraft().catch(()=>{});}});
root.addEventListener('click',async event=>{
 const sourceActionNode=event.target.closest('[data-source-action]');if(sourceActionNode){try{await sourceAction(sourceActionNode);}catch{message(sw().error);}return;}
 const action=event.target.closest('[data-row-action]');if(action){try{await rowAction(action);}catch{message(rw().error);}return;}
 const today=event.target.closest('[data-today]');if(today){if(pending)return;const field=info.fields.find(f=>f.key===today.dataset.today),value=currentFieldValue(field),[clock,period]=value.split(' ');document.querySelector(`[name="${field.key}"]`).value=field.type==='time'&&field.time_format==='12'?clock:value;const selector=document.querySelector(`[name="@period:${field.key}"]`);if(selector)selector.value=period;requestId=newId();saveDraft().catch(()=>{});return;}
 if(event.target.id!=='preview'||pending)return;try{const form=document.querySelector('#entry');if(!form.reportValidity())return;await saveDraft();const result=await api('/preview',{values:values(),options:printOptions(),request_id:requestId});document.querySelector('#previews').innerHTML=result.pages.map(p=>`<img alt="${w.preview}" src="${p.image}"><p>${p.length_mm} × ${p.width_mm} mm</p>`).join('');message('');}catch(error){message(error.message==='LOGIN_REQUIRED'?w.login:w.required);}
});
root.addEventListener('submit',async event=>{event.preventDefault();if(event.target.id==='login'){try{await api('/login',Object.fromEntries(new FormData(event.target)));await boot();}catch{message(w.failed);}return;}await startPrint();});
boot().catch(()=>{root.textContent='صفحه در دسترس نیست / Page unavailable / الصفحة غير متاحة';});
setInterval(()=>refreshPrinter(),2000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden){refreshPrinter();if(activeTicket)trackJob(activeTicket);}});
window.addEventListener('online',()=>{refreshPrinter();if(activeTicket)trackJob(activeTicket);});
