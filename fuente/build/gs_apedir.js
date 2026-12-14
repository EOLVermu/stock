// Prueba: un segundo pedido al mismo proveedor en menos de 2 minutos se rechaza (node gs_duplicado.js)
const fs=require('fs'); const S=JSON.parse(fs.readFileSync('sheets.json'));
const isF=v=>typeof v==='string'&&v.startsWith('=');
function sheet(name){ const d=S[name]; const rg=(r,c,nr=1,nc=1)=>{ const o={
    getValues:()=>Array.from({length:nr},(_,i)=>Array.from({length:nc},(_,j)=>{const v=(d[r-1+i]||[])[c-1+j]??''; return isF(v)?'':v;})),
    getFormulas:()=>Array.from({length:nr},(_,i)=>Array.from({length:nc},(_,j)=>{const v=(d[r-1+i]||[])[c-1+j]??''; return isF(v)?v:'';})),
    getValue:()=>(d[r-1]||[])[c-1]??'', setValues:v=>{v.forEach((row,i)=>{d[r-1+i]=d[r-1+i]||[]; row.forEach((x,j)=>d[r-1+i][c-1+j]=x)}); return o;},
    setValue:x=>{d[r-1]=d[r-1]||[]; d[r-1][c-1]=x; return o;}, setNumberFormat(){return o;}, setFontWeight(){return o;}}; return o;};
  return { getLastRow:()=>{let n=d.length; while(n>1&&(d[n-1]||[]).every(v=>v===''||v==null))n--; return n;},
  getLastColumn:()=>Math.max(1,...d.map(r=>r.length)), getRange:rg, setFrozenRows(){}, deleteRow:r=>d.splice(r-1,1)};}
global.SpreadsheetApp={getActive:()=>({getSheetByName:n=>S[n]?sheet(n):null, insertSheet:n=>{S[n]=[[]]; return sheet(n);}, getSpreadsheetTimeZone:()=> 'Europe/Madrid'})};
global.LockService={getScriptLock:()=>({waitLock(){},releaseLock(){}})};
const C={}; global.CacheService={getScriptCache:()=>({get:k=>C[k]??null,put:(k,v)=>{C[k]=v},remove:k=>{delete C[k]}})};
let n=0; global.Utilities={formatDate:()=> '261207-1200'+String(++n).padStart(2,'0')}; global.Session={getScriptTimeZone:()=> 'Europe/Madrid'};
eval(fs.readFileSync('../out/Code.gs','utf8')+';global.T={marcarPedidoHecho,usuarios_,guardarRecuento,guardarCantidades}');
const adm=T.usuarios_().find(u=>u.rol==='Administrador'&&u.activo&&u.pin); const A={nombre:adm.nombre,pin:adm.pin};
const H=S.Productos[0], c=k=>H.indexOf(k);
const deProv=pv=>S.Productos.slice(1).filter(r=>r[c('Proveedor')]===pv);
const pv=S.Productos[1][c('Proveedor')], [a,b,d]=deProv(pv);
let f=0;
// admin: a=0 (no pedir esta vez), b=5, d=2
T.guardarCantidades(A,{items:[{id:a[0],aPedir:0},{id:b[0],aPedir:5},{id:d[0],aPedir:2}]});
console.log('antes del pedido:',a[c('A pedir')],b[c('A pedir')],d[c('A pedir')]);
T.marcarPedidoHecho(A,{proveedor:pv,items:[{id:b[0],cantidad:5},{id:d[0],cantidad:2}]});
console.log('tras el pedido:',JSON.stringify([a[c('A pedir')],b[c('A pedir')],d[c('A pedir')]]));
if([a,b,d].some(r=>r[c('A pedir')]!=='')){f++;console.log('FALLO: quedan cantidades a mano');}
// recuento limpia un 0 viejo
T.guardarCantidades(A,{items:[{id:a[0],aPedir:0}]});
T.guardarRecuento(A,{items:[{id:a[0],actual:0}]});
console.log('tras recontar:',JSON.stringify(a[c('A pedir')]));
if(a[c('A pedir')]!==''){f++;console.log('FALLO: el recuento no limpia');}
// pero si el recuento trae cantidad a mano, se respeta
T.guardarRecuento(A,{items:[{id:a[0],actual:1,aPedir:3}]}); if(a[c('A pedir')]!==3){f++;console.log('FALLO manual en recuento',a[c('A pedir')]);}
console.log(f?f+' FALLOS':'TODO BIEN');
