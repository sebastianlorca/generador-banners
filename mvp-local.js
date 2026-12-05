(function(){
const choose=document.getElementById('chooseOutputFolder');
const clear=document.getElementById('clearOutputFolder');
const status=document.getElementById('outputFolderStatus');
let directory=null;
let writes=Promise.resolve();
let folderChanged=false;
let folderUpdates=Promise.resolve();
async function accessFolderPreference(mode,action){
const db=await new Promise((resolve,reject)=>{
const request=indexedDB.open('pcf-banners',1);
request.onupgradeneeded=()=>request.result.createObjectStore('preferences');
request.onsuccess=()=>resolve(request.result);
request.onerror=()=>reject(request.error);
});
try{
return await new Promise((resolve,reject)=>{
const transaction=db.transaction('preferences',mode);
const request=action(transaction.objectStore('preferences'));
transaction.oncomplete=()=>resolve(request.result);
transaction.onabort=()=>reject(transaction.error);
});
}finally{db.close()}
}
function rememberFolder(handle){
const update=folderUpdates.then(()=>accessFolderPreference('readwrite',store=>handle?store.put(handle,'outputFolder'):store.delete('outputFolder')));
folderUpdates=update.catch(()=>{});
return update;
}
function showFolder(){
status.textContent=directory?.name??'Descargas del navegador';
clear.hidden=!directory;
}
const pickerSupported=typeof window.showDirectoryPicker==='function';
const restored=pickerSupported?accessFolderPreference('readonly',store=>store.get('outputFolder')).then(handle=>{
if(!folderChanged&&handle?.kind==='directory'){directory=handle;showFolder()}
}).catch(()=>{}):Promise.resolve();
choose.addEventListener('click',async()=>{
let handle;
try{
handle=await window.showDirectoryPicker({id:'banner-output',mode:'readwrite'});
}catch(error){
if(error.name!=='AbortError')status.textContent='No se pudo abrir el selector de carpetas.';
return;
}
folderChanged=true;
directory=handle;
try{
await rememberFolder(handle);
if(directory===handle)showFolder();
}catch{
if(directory===handle){showFolder();status.textContent=handle.name+' (solo durante esta sesión)'}
}
});
clear.addEventListener('click',async()=>{
const previous=directory;
folderChanged=true;
directory=null;
showFolder();
try{await rememberFolder(null)}catch{
if(!directory){directory=previous;showFolder();status.textContent='No se pudo quitar la carpeta guardada.'}
}
});
if(!pickerSupported){
choose.disabled=true;
status.textContent='Este navegador usa su carpeta de descargas.';
}
window.bannerOutputFolder=async()=>{
if(!directory&&!folderChanged)await restored;
if(!directory)return null;
const target=directory;
if(typeof target.requestPermission==='function'&&await target.requestPermission({mode:'readwrite'})!=='granted'){
throw new Error('El navegador requiere permiso de escritura para guardar en '+target.name+'.');
}
return {name:target.name,save(blob,name,extension){
const write=writes.then(async()=>{
let filename=name+extension;
for(let suffix=2;;suffix++){
try{await target.getFileHandle(filename)}catch(error){
if(error.name==='NotFoundError')break;
if(error.name!=='TypeMismatchError')throw error;
}
filename=name+' ('+suffix+')'+extension;
}
const file=await target.getFileHandle(filename,{create:true});
const stream=await file.createWritable();
try{await stream.write(blob);await stream.close()}catch(error){
await stream.abort().catch(()=>{});
throw error;
}
});
writes=write.catch(()=>{});
return write;
}};
};
})();

(async function(){
const selector=document.getElementById('selector-campana'),status=document.getElementById('status');
document.getElementById('generate').disabled=true;selector.disabled=true;
if(!['http:','https:'].includes(location.protocol)){status.textContent='Abre iniciar-mvp.cmd para usar el servidor local.';return}
window.bannerCampaigns=[];
const placeholder=document.createElement('option');placeholder.value='';placeholder.disabled=true;placeholder.selected=true;placeholder.textContent='Selecciona una opción';selector.replaceChildren(placeholder);
try{
const response=await fetch('/api/campaigns',{cache:'no-store'});
if(!response.ok){const error=await response.json();throw new Error(error.error||'Error HTTP '+response.status)}
const payload=await response.json();
if(!Array.isArray(payload.entries))throw new Error('El servidor no devolvió un listado de campañas. Reinicia iniciar-mvp.cmd.');
for(const entry of payload.entries){
if(!entry.meta?.uuid||!entry.meta?.name)throw new Error('Campaña sin nombre o UUID.');
const option=document.createElement('option');option.value=entry.meta.uuid;option.textContent=entry.meta.name;
option.dataset.contentUrl='/api/campaigns/'+entry.meta.uuid;option.dataset.locale='es';selector.append(option);
window.bannerCampaigns.push(entry);
}
if(!payload.entries.length)throw new Error('No hay campañas publicadas disponibles en Modyo.');
selector.disabled=false;
const script=document.createElement('script');script.src='mvp-local-generator.js?v='+Date.now();document.body.append(script);
}catch(error){status.textContent='No se pudieron cargar las campanas: '+error.message;status.classList.add('error')}
})();
