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
eval(fs.readFileSync('../out/Code.gs','utf8')+';global.T={marcarPedidoHecho,usuarios_}');
const adm=T.usuarios_().find(u=>u.rol==='Administrador'&&u.activo&&u.pin); const A={nombre:adm.nombre,pin:adm.pin};
const p=S.Productos[1], prov=p[2], id=p[0];
const pend=()=>S.Pedidos.filter(r=>r[2]===prov&&r[12]==='Pendiente').length;
const antes=pend();
T.marcarPedidoHecho(A,{proveedor:prov,items:[{id,cantidad:2}]}); console.log('primer pedido: filas pendientes', antes,'→',pend());
try{ T.marcarPedidoHecho(A,{proveedor:prov,items:[{id,cantidad:2}]}); console.log('FALLO: el repetido se ha apuntado'); process.exit(1);}catch(e){ console.log('repetido rechazado →', e.message); }
console.log('filas pendientes', pend(), pend()===antes+1 ? 'TODO BIEN' : 'FALLO');
