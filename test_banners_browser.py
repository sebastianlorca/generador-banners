"""Prueba de navegador con servicios simulados; no comprueba Google ni PC Factory."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import subprocess
import threading
import re
import struct
import tempfile
import zlib
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent
TEST = r'''
<script>
(async()=>{
const $=id=>document.getElementById(id),wait=async predicate=>{for(let i=0;i<300;i++){if(await predicate())return;await new Promise(r=>setTimeout(r,50))}throw Error('Tiempo de espera agotado')},assert=(v,m)=>{if(!v)throw Error(m)};
try{
await wait(()=>window.bannerGenerator);
assert(!bannerGenerator.snapshot().ready,'Inicio sin campaña individual');
assert(bannerCampaigns.length===6&&$('selector-campana').options.length===7,'Listado dinámico con sexta campaña');
assert([...$('selector-campana').options].some(option=>option.value==='11111111-2222-3333-4444-555555555555'&&option.textContent==='Nueva campaña'),'Campaña nueva sin cambios en HTML');
$('generationMode').value='massive';$('generationMode').dispatchEvent(new Event('change'));
assert($('selector-campana').disabled&&$('selector-campana').closest('section').hidden,'Campaña solo individual');
assert($('sheetWeek').options.length===53&&$('sheetWeek').options[52].value==='W53'&&!$('sheetWeek').disabled,'Semanas disponibles antes de cargar');
$('sheetWeek').value='W45';$('loadSheets').click();await wait(()=>$('sheetSummary').children.length===4);
assert($('sheetSummary').children.length===4,'Resumen');
assert($('sheetStatus').textContent.includes('4 banners · 4 listos · 0 por revisar'),'Conteo inicial de tarjetas');
assert($('sheetSummary').firstElementChild.querySelector('.batch-card-title').textContent&&$('sheetSummary').firstElementChild.dataset.state==='ready','Tarjeta con nombre y estado');
for(const input of document.querySelectorAll('.format-options input')){
if(input.checked&&!['formatDesk','formatMobile'].includes(input.id))input.click();
}
const groupRows=$('sheetSummary').children;
const groupFormat=(index,key)=>groupRows[index].querySelector('[data-format="'+key+'"]');
const firstFormats=[...groupRows[0].querySelectorAll('[data-format]')];
const initiallySelected=firstFormats.filter(input=>input.checked);
const allFormats=groupRows[0].querySelector('.batch-group-formats input');
assert(allFormats.indeterminate,'Todos indica seleccion parcial');
allFormats.click();
assert(allFormats.checked&&firstFormats.every(input=>input.checked)&&!groupFormat(1,'story').checked,'Marcar todos solo en el primer banner');
allFormats.click();
assert(firstFormats.every(input=>!input.checked)&&groupRows[0].dataset.state==='review','Desmarcar todos actualiza el estado');
initiallySelected.forEach(input=>input.click());
assert(allFormats.indeterminate&&groupRows[0].dataset.state==='ready','Restaurar seleccion parcial');
groupFormat(0,'mobile').click();
groupFormat(2,'desk').click();
groupFormat(2,'mobile').click();
assert(groupRows[2].dataset.state==='review'&&$('sheetStatus').textContent.includes('1 por revisar'),'Estado al desmarcar todos los formatos');
$('generate').click();
await wait(()=>$('status').textContent.startsWith('Proceso terminado:'));
assert(document.querySelectorAll('[role=tab]').length===3&&document.querySelectorAll('iframe').length===2,'Generar solo los grupos con formatos seleccionados');
assert(![...document.querySelectorAll('[role=tab]')].some(tab=>tab.title==='E9: 1 - 2'),'El grupo sin formatos no tiene pestaña');
assert($('status').textContent.includes('Sin formatos: 1'),'Informar grupo omitido');
groupFormat(2,'mobile').click();
$('generate').click();
await wait(()=>!$('generate').disabled&&$('status').textContent.startsWith('Proceso terminado:'));
const tabs=[...document.querySelectorAll('[role=tab]')],frames=[...document.querySelectorAll('iframe')];
assert(tabs.length===4&&frames.length===3,'Pestañas y continuidad tras error: '+tabs.length+'/'+frames.length+' '+document.querySelectorAll('.batch-panel')[0]?.textContent);
assert(tabs[1].dataset.error==='true','Error por grupo');
const first=frames[0].contentDocument,second=frames[1].contentDocument;
const previewLink=first.getElementById('canvas').closest('a');
await wait(()=>previewLink?.href.startsWith('blob:'));
const initialPreviewUrl=previewLink.href;
assert(previewLink.target==='_blank'&&(await(await fetch(initialPreviewUrl)).blob()).type==='image/png','Vista previa Blob PNG con enlace nativo a nueva pestaña');
assert(frames[0].contentWindow.bannerGenerator.snapshot().campaign==='40dd98db-cdc8-4d40-9950-a195bdbde8a5','Cruce por slug normalizado');
assert(frames[1].contentWindow.bannerGenerator.snapshot().campaign==='11111111-2222-3333-4444-555555555555','Campana distinta por grupo mediante UUID');
assert(first.getElementById('formatDesk').checked&&!first.getElementById('formatMobile').checked,'Primer grupo solo Desk');
assert(!second.getElementById('formatDesk').checked&&second.getElementById('formatMobile').checked,'Otro grupo solo Mobile');
const batchMobile=second.querySelector('#mobilePreviews canvas');
const batchPlatePixel=(x,y)=>Array.from(batchMobile.getContext('2d').getImageData(x,y,1,1).data).slice(0,3).join(',');
const batchPlate=$('mobilePricePlate');
assert(batchPlatePixel(250,303)==='142,232,178','Mobile horizontal inicial en Masivo');
batchPlate.value='vertical';batchPlate.dispatchEvent(new Event('change'));
assert(batchPlatePixel(243,332)==='169,228,176','Cambiar Mobile masivo a vertical');
batchPlate.value='horizontal';batchPlate.dispatchEvent(new Event('change'));
assert(batchPlatePixel(250,303)==='142,232,178','Volver a Mobile horizontal en Masivo');
await wait(()=>tabs[0].getAttribute('aria-selected')==='true'&&getComputedStyle(tabs[0]).backgroundColor!==getComputedStyle(tabs[2]).backgroundColor);
assert(first.getElementById('download').disabled===false,'Descarga habilitada');
assert(first.getElementById('titleLeft').value==='Celular ZTE®','Titulo masivo convierte Smartphone a Celular y conserva la marca');
const toggles=[...document.querySelectorAll('.sheet-prices-toggle')];
assert(toggles[0].checked&&first.getElementById('priceLeft').value==='619990','Precios de planilla iniciales');
assert(first.getElementById('referenceLeft').value==='1029990','Referencial de planilla');
assert(first.getElementById('discountLeft').textContent.includes('40'),'Descuento de planilla');
toggles[0].checked=false;toggles[0].dispatchEvent(new Event('change'));
assert(first.getElementById('priceLeft').value==='100'&&first.getElementById('referenceLeft').value==='200','Restaurar endpoint');
await wait(()=>previewLink.href.startsWith('blob:')&&previewLink.href!==initialPreviewUrl);
assert(second.getElementById('priceRight').value==='799990','Orden e independencia de precios');
toggles[0].checked=true;toggles[0].dispatchEvent(new Event('change'));
assert(first.getElementById('priceLeft').value==='619990'&&!first.getElementById('download').disabled,'Volver a planilla y descargar');
assert(!toggles[2].checked&&toggles[2].disabled,'Precios ausentes usan endpoint');
const input=first.getElementById('nameLeft');input.value='Nombre editado';input.dispatchEvent(new Event('input',{bubbles:true}));
tabs[2].click();tabs[0].click();assert(input.value==='Nombre editado','Conservar edición');
assert(second.getElementById('nameLeft').value!=='Nombre editado','Aislar grupos');
const cutout=first.getElementById('removeWhiteLeft');cutout.checked=false;cutout.dispatchEvent(new Event('change'));await wait(()=>!first.getElementById('imageLeft').disabled);
assert(second.getElementById('removeWhiteLeft').checked,'Recorte independiente entre banners');
cutout.checked=true;cutout.dispatchEvent(new Event('change'));await wait(()=>!first.getElementById('imageLeft').disabled);
const imageSource=first.getElementById('imageSourceLeft');
assert(first.getElementById('imageLeft').value==='0'&&first.getElementById('imageLeft').options[0].disabled&&imageSource.textContent.includes('foto original'),'Masivo selecciona la foto original y bloquea Drive cuando falta el PNG');
const third=frames[2].contentDocument;
assert(third.getElementById('imageThird').value==='-1'&&third.getElementById('imageSourceThird').textContent.includes('Google Drive'),'Masivo prioriza el PNG');
assert(imageSource.textContent.includes('1000'),'Versi?n 1000 al generar');
const custom=first.getElementById('customImageLeft'),image=first.getElementById('imageLeft');assert(custom.type==='file'&&custom.accept==='image/*','Selector de archivo personalizado');const customData=new frames[0].contentWindow.DataTransfer();customData.items.add(new frames[0].contentWindow.File([await(await fetch('/custom.svg')).blob()],'foto.svg',{type:'image/svg+xml'}));custom.files=customData.files;custom.dispatchEvent(new Event('change'));await wait(()=>!image.disabled);
assert(image.value==='11'&&cutout.disabled,'Imagen personalizada sin controles de recorte');
assert(imageSource.textContent.includes('personalizada'),'Origen de imagen personalizada');
const pixels=first.getElementById('canvas').getContext('2d').getImageData(0,0,1920,525).data;let whites=0;for(let i=0;i<pixels.length;i+=4)if(pixels[i]===255&&pixels[i+1]===255&&pixels[i+2]===255&&pixels[i+3]===255)whites++;
assert(whites>100,'Conservar blancos de la imagen personalizada');
image.value='1';image.dispatchEvent(new Event('change'));await wait(()=>!image.disabled);assert(image.value==='1'&&!cutout.disabled,'Volver al catalogo');
assert(imageSource.textContent.includes('250'),'Versi?n 250 al fallar la de 1000');
image.value='11';image.dispatchEvent(new Event('change'));await wait(()=>!image.disabled);assert(image.value==='11','Reutilizar archivo adjunto');
const invalidData=new frames[0].contentWindow.DataTransfer();invalidData.items.add(new frames[0].contentWindow.File(['imagen invalida'],'rota.png',{type:'image/png'}));custom.files=invalidData.files;custom.dispatchEvent(new Event('change'));await wait(()=>!image.disabled);assert(image.value==='1'&&!first.getElementById('download').disabled,'Archivo invalido vuelve al catalogo y permite exportar');
$('exportFormat').value='webp';$('exportFormat').dispatchEvent(new Event('change'));
assert(first.getElementById('exportFormat').value==='webp','Formato compartido');
const sent=[];
for(const frame of [frames[0],frames[1]]){
frame.contentWindow.HTMLAnchorElement.prototype.click=function(){sent.push(this.download)};
}
document.querySelector('.batch-downloads button').click();
await wait(()=>!document.querySelector('.batch-downloads button').disabled);
assert(sent.length===1&&sent[0].startsWith('banner-')&&sent[0].endsWith('.webp'),'Descarga masiva del grupo activo');
sent.length=0;
await frames[1].contentWindow.bannerGenerator.downloadAll();
assert(sent.length===2&&sent.every(name=>name.startsWith('banner-mobile-')&&name.endsWith('.webp')),'Descargar todas las piezas Mobile del grupo');
const storage=await navigator.storage.getDirectory();
const outputFolder=await storage.getDirectoryHandle('banners-'+Date.now(),{create:true});
window.showDirectoryPicker=async options=>{
assert(options.mode==='readwrite','Solicitar permiso de escritura');
return outputFolder;
};
$('chooseOutputFolder').click();
await wait(()=>$('outputFolderStatus').textContent===outputFolder.name);
const reopened=document.createElement('iframe');reopened.src='/mvp.html';document.body.append(reopened);
await wait(()=>reopened.contentDocument?.getElementById('outputFolderStatus')?.textContent===outputFolder.name);
assert((await reopened.contentWindow.bannerOutputFolder()).name===outputFolder.name,'Recordar carpeta en una nueva carga');
reopened.remove();
const savedMessage=await frames[1].contentWindow.bannerGenerator.downloadAll();
assert(savedMessage.includes(outputFolder.name)&&sent.length===2,'Guardar Masivo en carpeta sin descargas del navegador');
for(const name of sent){
const file=await (await outputFolder.getFileHandle(name)).getFile();
assert(file.size>0,'Archivo WebP guardado en carpeta');
}
const canvas=first.getElementById('canvas');const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/webp'));assert(blob?.type==='image/webp','Exportar WebP real');
$('generationMode').value='individual';$('generationMode').dispatchEvent(new Event('change'));
assert(!$('individualResults').hidden&&!$('left').disabled,'Modo individual');
$('selector-campana').selectedIndex=1;$('selector-campana').dispatchEvent(new Event('change'));
await wait(()=>bannerGenerator.snapshot().ready);
const config=bannerGenerator.snapshot();Object.keys(config.formats).forEach(k=>config.formats[k]=true);
const result=await bannerGenerator.run({...config,ids:['1','2','3']});assert(result.ok,'Generación individual con siete formatos');
assert($('imageLeft').value==='0'&&$('imageLeft').options[0].disabled&&$('imageSourceLeft').textContent.includes('foto original'),'Individual selecciona la foto original y bloquea Drive cuando falta el PNG');
assert($('imageRight').value==='1'&&$('imageRight').options[0].disabled&&$('imageSourceRight').textContent.includes('1000'),'Foto 1 cuando el PNG es inválido y falta la original');
assert($('imageThird').value==='-1'&&$('imageSourceThird').textContent.includes('Google Drive'),'Individual prioriza el PNG');
assert($('removeWhiteThird').disabled&&$('removeInteriorThird').disabled,'El PNG conserva blancos exteriores e interiores');
assert(document.querySelectorAll('#individualResults canvas').length===19,'Canvas de siete formatos');
assert($('titleLeft').value==='Celular ZTE®','Titulo individual convierte Smartphone a Celular y conserva la marca');
assert($('downloadAll')&&!$('downloadAll').disabled,'Descarga masiva disponible en modo Individual');
$('download').click();
await wait(()=>$('status').textContent.includes('Archivo guardado'));
const savedDesk=await (await outputFolder.getFileHandle('banner-1-2-3.webp')).getFile();
assert(savedDesk.size>0,'Descarga individual comparte la carpeta');
$('download').click();
await wait(async()=>await outputFolder.getFileHandle('banner-1-2-3 (2).webp').then(handle=>handle.getFile()).then(file=>file.size>0).catch(()=>false));
$('clearOutputFolder').click();
assert(!await window.bannerOutputFolder(),'Quitar carpeta restablece las descargas del navegador');
await wait(()=>document.querySelectorAll('#individualResults a.banner-preview-link[href^="blob:"]').length===19);
const individualPreview=$('canvas').closest('a');
assert((await(await fetch(individualPreview.href)).blob()).type==='image/webp','Blob de vista previa respeta selector WebP');
const pixel=(container,x,y)=>Array.from($(container).querySelector('canvas').getContext('2d').getImageData(x,y,1,1).data).slice(0,3).join(',');
const selectPlate=value=>{$('mobilePricePlate').value=value;$('mobilePricePlate').dispatchEvent(new Event('change'))};
assert(config.mobilePricePlate==='horizontal'&&pixel('mobilePreviews',250,303)==='142,232,178','Mobile horizontal por defecto');
selectPlate('vertical');
assert(pixel('mobilePreviews',243,332)==='169,228,176','SVG vertical con grupo DCTO visible');
assert(pixel('storyPreviews',885,1480)==='142,232,178','SVG horizontal en Storie');
bannerGenerator.setPrices([{efectivo:100,referencia:100},{efectivo:100,referencia:0},{efectivo:100,referencia:100}]);
assert(pixel('mobilePreviews',243,332)!=='169,228,176','Ocultar DCTO con descuento cero');
assert(pixel('storyPreviews',885,1480)==='142,232,178','Conservar verde del horizontal sin descuento');
bannerGenerator.setPrices([{efectivo:100,referencia:200},{efectivo:100,referencia:200},{efectivo:100,referencia:200}]);
assert(pixel('mobilePreviews',243,332)==='169,228,176','Restaurar DCTO al volver el descuento');
selectPlate('horizontal');
assert(pixel('mobilePreviews',250,303)==='142,232,178','Volver a Mobile horizontal');
assert(pixel('storyPreviews',885,1480)==='142,232,178','Storie conserva el portaprecio');
for(const [id,value] of [['zoomLeftNumber',200],['offsetLeftXNumber',100],['offsetLeftYNumber',200],['mobileZoomLeftNumber',175]]){
$(id).value=value;$(id).dispatchEvent(new Event('input'));
}
$('toleranceLeft').value=60;$('toleranceLeft').dispatchEvent(new Event('change'));
await wait(()=>!$('removeWhiteLeft').disabled);
$('removeWhiteLeft').click();
await wait(()=>!$('removeWhiteLeft').disabled);
const savedSettings=JSON.parse(localStorage.getItem('pcf-banners:individual-image-settings'));
assert(savedSettings.zoom===200&&savedSettings.offsetX===100&&savedSettings.offsetY===200&&savedSettings.tolerance===60&&savedSettings.removeWhite===false,'Guardar los ajustes combinados de la imagen');
assert((await bannerGenerator.run({...config,ids:['3']})).ok,'Generar otro producto');
assert($('zoomLeft').value==='200'&&!$('removeWhiteLeft').checked,'Otro producto hereda la configuracion Individual');
assert((await bannerGenerator.run({...config,ids:['3','4']})).ok,'Generar otro producto en otro campo');
assert($('zoomRight').value==='200'&&$('zoomRightNumber').value==='200'&&$('offsetRightX').value==='100'&&$('offsetRightY').value==='200'&&$('mobileZoomRight').value==='175'&&$('toleranceRight').value==='60'&&!$('removeWhiteRight').checked,'Aplicar configuracion compartida a todos los controles del producto nuevo');
$('resetImageSettings1').click();
await wait(()=>!$('imageRight').disabled);
assert($('zoomRight').value==='100'&&$('offsetRightXNumber').value==='0'&&$('offsetRightYNumber').value==='0'&&$('mobileZoomRight').value==='100'&&$('toleranceRight').value==='35'&&$('removeWhiteRight').checked,'Restaurar controles de imagen a sus valores por defecto');
assert(localStorage.getItem('pcf-banners:individual-image-settings')===null,'Borrar los ajustes compartidos al restaurar');
assert($('imageRight').value==='0'&&$('imageRight').options[0].disabled,'Drive sigue bloqueado mientras falta el archivo');
const fetchImage=window.fetch;
try{
window.fetch=(url,...args)=>fetchImage(url==='/api/drive-image?id=4'?'/api/drive-image?id=3':url,...args);
assert((await bannerGenerator.run({...config,ids:['3','4']})).ok,'Regenerar después de actualizar Drive');
assert($('imageRight').value==='-1'&&!$('imageRight').options[0].disabled&&$('removeWhiteRight').disabled,'El PNG nuevo vuelve a activar y seleccionar Drive');
}finally{window.fetch=fetchImage}
$('sheetCycle').value='43';$('sheetCycle').dispatchEvent(new Event('change'));assert($('sheetSummary').children.length===3,'Segundo ciclo');
assert($('sheetStatus').textContent.includes('1 listos · 2 por revisar')&&$('sheetSummary').children[1].querySelector('.batch-card-badge').textContent.includes('Sin campaña'),'Campaña pendiente visible en tarjeta y conteo');
$('generationMode').value='massive';$('generationMode').dispatchEvent(new Event('change'));
await bannerBatch.generate();assert(document.querySelectorAll('iframe').length===1,'Generar segundo ciclo');
assert(document.querySelectorAll('.batch-panel')[1].textContent.includes('no ten\u00eda concepto'),'Omitir concepto vacio');
assert($('status').textContent.includes('IDs inválidos: P43')&&!$('status').textContent.includes('Sin formatos'),'Omitir solo el grupo con IDs inválidos');
const batchPrefix='pcf-banners:batch:';
const cycleKey=batchPrefix+$('sheetSource').value.match(/\/d\/([^/]+)/)[1]+':W45:43';
const otherCycleKey=cycleKey.replace(/43$/,'9');
const editBatch=(id,value)=>{
const frame=document.querySelector('iframe'),input=frame.contentDocument.getElementById(id);
input.value=value;input.dispatchEvent(new frame.contentWindow.Event('input'));
};
editBatch('zoomLeftNumber',190);
editBatch('titleLeft','Titulo de prueba');
editBatch('priceLeft',125);
assert(localStorage.getItem(cycleKey).includes('Titulo de prueba'),'Guardar las ediciones por semana y ciclo');
await bannerBatch.generate();
const restored=document.querySelector('iframe').contentDocument;
assert(restored.getElementById('zoomLeft').value==='190'&&restored.getElementById('titleLeft').value==='Titulo de prueba'&&restored.getElementById('priceLeft').value==='125','Restaurar ediciones al regenerar el ciclo');
restored.getElementById('resetImageSettings0').click();
await wait(()=>!restored.getElementById('imageLeft').disabled);
assert(restored.getElementById('zoomLeft').value==='100'&&restored.getElementById('titleLeft').value==='Celular ZTE®'&&!localStorage.getItem(cycleKey),'Restablecer solo el producto y borrar su edicion');
editBatch('zoomLeftNumber',175);
localStorage.setItem(otherCycleKey,'{}');
window.confirm=()=>true;
$('clearBatchSettings').click();
assert(!localStorage.getItem(cycleKey)&&localStorage.getItem(otherCycleKey)==='{}','Borrar solo el ciclo seleccionado');
$('batchClearScope').value='all';$('clearBatchSettings').click();
assert(!localStorage.getItem(otherCycleKey),'Borrar los ciclos de Masivo');
$('sheetCycle').value='9';$('sheetCycle').dispatchEvent(new Event('change'));
$('onlyNewBanners').click();
assert(groupRows[1].dataset.state==='excluded'&&groupFormat(1,'desk').disabled&&!groupFormat(1,'desk').checked,'Deseleccionar los estados fuera del filtro');
assert(groupRows[0].dataset.state==='ready'&&groupRows[2].dataset.state==='ready','Seleccionar Ingresado y Cambio en Morado');
await bannerBatch.generate();
assert(document.querySelectorAll('[role=tab]').length===2&&document.querySelectorAll('iframe').length===2&&$('status').textContent.includes('Fuera del filtro: 2'),'Generar solo los banners filtrados');
$('sheetCycle').value='43';$('sheetCycle').dispatchEvent(new Event('change'));
assert(groupRows[0].dataset.state==='ready'&&groupRows[1].dataset.state==='excluded','Aplicar el filtro al estado del ciclo de fin de semana');
$('sheetCycle').value='9';$('sheetCycle').dispatchEvent(new Event('change'));
$('onlyNewBanners').click();
assert(groupFormat(1,'desk').checked&&!groupFormat(1,'desk').disabled,'Quitar el filtro recupera los formatos del resto');
// Un concepto desconocido y uno vacío deben omitir sus grupos sin consultar productos.
window.bannerCampaigns=[];
await bannerBatch.generate();
assert(!document.querySelector('iframe')&&document.querySelector('.batch-panel').textContent.includes('no se encontró diseño'),'Omitir conceptos sin coincidencia');
document.body.setAttribute('data-test-result','PASS');
}catch(error){document.body.setAttribute('data-test-result','FAIL: '+error.message)}
})();
</script>'''


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, *args):
        pass

    def do_GET(self):
        request = urlsplit(self.path)
        params = parse_qs(request.query)
        mime = 'application/json'
        if request.path == '/api/campaigns':
            names = ['Banner Principal Web Desk (1 producto)', 'Banner Principal Web Desk (2 productos)', 'Banner Principal Web Desk (3 productos)', 'Banner Principal Web Mobile', 'Banner Stories', 'Pantalla FHD', 'Banner Mini Totem', 'Horizontal 5760', 'Horizontal 3840']
            uuids = ['40dd98db-cdc8-4d40-9950-a195bdbde8a5', 'ddd3ff5d-88dd-4ca7-86f6-959313238eea', '0b5d9f6d-4a44-4a52-83c7-d8634799ca0d', 'f1bbd79b-c557-4f2f-80bd-8d101480f810', 'a1a77a6a-dc62-4fd9-983f-f1f8562d7a2f', '11111111-2222-3333-4444-555555555555']
            content = json.dumps({'entries': [{'meta': {'uuid': uuid, 'slug': 'toma-tu-like' if i == 0 else 'nueva-campana' if i == 5 else uuid, 'name': 'Nueva campaña' if i == 5 else 'Campaña simulada'}, 'fields': {name: {'url': 'https://assets-v3.pcfactory.cl/uploads/fixture.svg'} for name in names}} for i, uuid in enumerate(uuids)]}).encode()
        elif request.path.startswith('/api/campaigns/'):
            names = ['Banner Principal Web Desk (1 producto)', 'Banner Principal Web Desk (2 productos)', 'Banner Principal Web Desk (3 productos)', 'Banner Principal Web Mobile', 'Banner Stories', 'Pantalla FHD', 'Banner Mini Totem', 'Horizontal 5760', 'Horizontal 3840']
            content = json.dumps({'meta': {'uuid': request.path.rsplit('/', 1)[-1], 'slug': 'toma-tu-like' if request.path.endswith('40dd98db-cdc8-4d40-9950-a195bdbde8a5') else request.path.rsplit('/', 1)[-1], 'name': 'Campaña simulada'}, 'fields': {name: {'url': 'https://assets-v3.pcfactory.cl/uploads/fixture.svg'} for name in names}}).encode()
        elif request.path == '/api/products':
            ids = params.get('productsIds', [])
            content = json.dumps([{'id': int(i), 'nombre': 'Producto ' + i, 'familia': {'nombre': 'Smartphone'}, 'marca': {'nombre': 'ZTE'}, 'precio': {'efectivo': 100, 'referencia': 200}, 'imagenes': {'0': {'250': 'https://assets.pcfactory.cl/public/foto/fixture.svg'}}} for i in ids if i != '999']).encode()
        elif request.path == '/api/sheets':
            def group(ids): return {'cell': 'E9', 'campaignCell': 'E3', 'campaignConcept': 'nueva-campana' if len(ids)==2 else '  Tóma tu LIKE  ', 'ids': ids, 'value': '-'.join(ids), 'error': '', 'sheetPrices': [{'efectivo': 619990, 'referencia': 1029990}, {'efectivo': 799990, 'referencia': 1189990}][:len(ids)] if len(ids) < 3 else None}
            content = json.dumps({'sheets': [{'name': 'W45', 'cycles': {
                '9': [{**group(['1']), 'sheetStatus': 'Ingresado', 'statusCell': 'E2'},
                      {**group(['999']), 'sheetStatus': 'Ingresado HTML no requiere VB°'},
                      {**group(['1', '2']), 'sheetStatus': '  Cambio en Morado  '},
                      {**group(['1', '2', '3']), 'sheetStatus': 'Listo, con OK del PM'}],
                '43': [{**group(['2']), 'sheetStatus': 'Cambio en Morado', 'statusCell': 'E36'},
                       {**group(['1']), 'sheetStatus': '', 'campaignConcept': '', 'campaignCell': 'F37'},
                       {**group(['1']), 'cell': 'P43', 'ids': [], 'value': 'MUNDO-IMPRESION-3D', 'error': 'IDs inválidos', 'sheetStatus': ''}]}}]}).encode()
        elif request.path == '/api/drive-image':
            mime = 'image/png'
            product_id = params.get('id', [''])[0]
            if product_id == '2':
                content = b'invalid png'
            elif product_id == '3':
                def chunk(kind, data):
                    return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind + data))
                content = (b'\x89PNG\r\n\x1a\n'
                           + chunk(b'IHDR', struct.pack('!2I5B', 128, 128, 8, 6, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress((b'\0' + b'\xff' * 512) * 128))
                           + chunk(b'IEND', b''))
            else:
                return self.send_error(404)
        elif request.path == '/custom.svg':
            mime = 'image/svg+xml'
            content = b'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128"><rect width="128" height="128" fill="white"/></svg>'
        elif request.path == '/api/image' and params.get('url', [''])[0] in (
            'https://assets.pcfactory.cl/public/foto/1/1_1000.jpg',
            'https://assets.pcfactory.cl/public/foto_original/2/google_1000.jpg',
        ):
            return self.send_error(404)
        elif request.path in ('/fixture.svg', '/api/image'):
            mime = 'image/svg+xml'
            content = b'<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128"><rect width="128" height="128" fill="#005544"/><circle cx="64" cy="64" r="32" fill="#aabbcc"/></svg>'
        elif request.path in ('/mvp.html', '/test.html'):
            mime = 'text/html; charset=utf-8'
            content = (ROOT / 'mvp.html').read_text(encoding='utf-8')
            content = re.sub(r'<link[^>]+https://fonts[^>]+>', '', content)
            content = content.replace('</select>', '<option value="obsolete">Cargando campaña 5...</option></select>', 1)
            if request.path == '/test.html':
                reset_settings = "<script>for(const key of Object.keys(localStorage)){if(key==='pcf-banners:individual-image-settings'||key.startsWith('pcf-banners:batch:'))localStorage.removeItem(key)}</script>"
                content = content.replace('<script src="mvp-local.js', reset_settings + '<script src="mvp-local.js')
                content = content.replace('</body>', TEST + '</body>')
            content = content.encode()
        elif request.path == '/mvp-local-generator.js':
            mime = 'text/javascript; charset=utf-8'
            content = (ROOT / 'mvp-local-generator.js').read_text(encoding='utf-8')
            start = content.index('async function loadFonts()')
            end = content.index('\n', start)
            content = (content[:start] + 'async function loadFonts(){}' + content[end:]).encode()
        else:
            return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        try:
            self.wfile.write(content)
        except (ConnectionAbortedError, BrokenPipeError):
            pass


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', 8876), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    profile = tempfile.TemporaryDirectory(prefix='banners-edge-', ignore_cleanup_errors=True)
    try:
        edge = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
        browser = subprocess.Popen([edge, '--headless', '--no-sandbox', '--disable-gpu', '--disable-background-networking', '--no-first-run', '--disable-extensions', '--user-data-dir=' + profile.name, '--remote-debugging-port=9223', 'http://127.0.0.1:8876/test.html'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        driver = r'''
        (async()=>{
        let page;for(let i=0;i<100;i++){try{page=(await(await fetch('http://127.0.0.1:9223/json')).json()).find(p=>p.url.includes('/test.html'));if(page)break}catch{}await new Promise(r=>setTimeout(r,100))}
        if(!page)throw Error('No se pudo iniciar Edge');
        const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));let id=0;const callbacks=new Map();
        ws.addEventListener('message',e=>{const data=JSON.parse(e.data);if(data.id){callbacks.get(data.id)?.(data);callbacks.delete(data.id)}});
        const call=(method,params={})=>new Promise(resolve=>{callbacks.set(++id,resolve);ws.send(JSON.stringify({id,method,params}))});
        let result;for(let i=0;i<350;i++){const response=await call('Runtime.evaluate',{expression:'document.body.getAttribute("data-test-result")'});result=response.result?.result?.value;if(result)break;await new Promise(r=>setTimeout(r,100))}
        console.log(result||'Sin resultado del navegador');ws.send(JSON.stringify({id:++id,method:'Browser.close'}));setTimeout(()=>process.exit(result==='PASS'?0:1),100);
        })().catch(e=>{console.log(e.message);process.exit(1)});
        '''
        try:
            result = subprocess.run(['node', '-e', driver], capture_output=True, timeout=48)
            print(result.stdout.decode('utf-8', errors='replace').strip())
            raise SystemExit(result.returncode)
        finally:
            if browser.poll() is None:
                browser.terminate()
                browser.wait(timeout=5)
    finally:
        server.shutdown()
        profile.cleanup()
