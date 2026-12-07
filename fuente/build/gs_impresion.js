// Prueba de las reservas con una hoja simulada: node gs_reservas.js (desde fuente/build)
const fs=require('fs'); const S=JSON.parse(fs.readFileSync('sheets.json'));
const isF=v=>typeof v==='string'&&v.startsWith('=');
function sheet(name){ const d=S[name]; const rg=(r,c,nr=1,nc=1)=>{ const o={
    getValues:()=>Array.from({length:nr},(_,i)=>Array.from({length:nc},(_,j)=>{const v=(d[r-1+i]||[])[c-1+j]??''; return isF(v)?'':v;})),
    getFormulas:()=>Array.from({length:nr},(_,i)=>Array.from({length:nc},(_,j)=>{const v=(d[r-1+i]||[])[c-1+j]??''; return isF(v)?v:'';})),
    getValue:()=>(d[r-1]||[])[c-1]??'',
    setValues:v=>{v.forEach((row,i)=>{d[r-1+i]=d[r-1+i]||[]; row.forEach((x,j)=>d[r-1+i][c-1+j]=x)}); return o;},
    setValue:x=>{d[r-1]=d[r-1]||[]; d[r-1][c-1]=x; return o;}, setNumberFormat(){return o;}, setFontWeight(){return o;}}; return o;};
  return { getLastRow:()=>{let n=d.length; while(n>1&&(d[n-1]||[]).every(v=>v===''||v==null))n--; return n;},
  getLastColumn:()=>Math.max(1,...d.map(r=>r.length)), getRange:rg, appendRow:row=>d.push(row), setFrozenRows(){}, deleteRow:r=>d.splice(r-1,1)};}
global.SpreadsheetApp={getActive:()=>({getSheetByName:n=>S[n]?sheet(n):null, insertSheet:n=>{S[n]=[[]]; return sheet(n);}, getSpreadsheetTimeZone:()=> 'Europe/Madrid'})};
global.LockService={getScriptLock:()=>({waitLock(){},releaseLock(){}})};
const C={}; global.CacheService={getScriptCache:()=>({get:k=>C[k]??null,put:(k,v)=>{C[k]=v},remove:k=>{delete C[k]}})};
global.ContentService={createTextOutput:t=>({setMimeType(){return t;}}),MimeType:{JSON:1}};
let n=0; const dos=x=>String(x).padStart(2,'0');
global.Utilities={formatDate:(d,tz,f)=> f==='HH:mm' ? dos(d.getHours())+':'+dos(d.getMinutes())
  : f==='yyyy-MM-dd' ? d.getFullYear()+'-'+dos(d.getMonth()+1)+'-'+dos(d.getDate()) : '261207'+String(++n).padStart(6,'0')};
global.Session={getScriptTimeZone:()=> 'Europe/Madrid'};
const P={}; global.PropertiesService={getScriptProperties:()=>({getProperty:k=>P[k]??null,setProperty:(k,v)=>{P[k]=v}})};
eval(fs.readFileSync('../out/Code.gs','utf8')+';global.T={obtenerReservas,guardarReserva,asignarMesas,doPost,usuarios_,guardarUsuario,entrar,enviarAImpresora,tomarImpresiones}');
let fallos=0;
const ok=(nombre,f)=>{try{const r=f(); console.log('OK  ',nombre); return r;}catch(e){fallos++; console.log('FALLO',nombre,'→',e.message);}};
const debeFallar=(nombre,f,texto)=>{try{f(); fallos++; console.log('FALLO',nombre,'(no ha dado error)');}catch(e){ if(texto && !e.message.includes(texto)){fallos++; console.log('FALLO',nombre,'→ error inesperado:',e.message);} else console.log('OK  ',nombre,'→',e.message);}};
S.Usuarios.push(['Básica Uno','1111','Básico','SÍ','SÍ'],['Básica Dos','2222','Básico','SÍ','']);
S.Usuarios[0][4]='Reservas';
const A={nombre:'Admin',pin:'1234'}, B={nombre:'Básica Uno',pin:'1111'}, N={nombre:'Básica Dos',pin:'2222'};
const R={desde:'2026-12-01',hasta:'2026-12-31'};
T.obtenerReservas(A,R);
let d=T.guardarReserva(A,{fecha:'2026-12-12',turno:'Cena',hora:'21:00',personas:4,nombre:'Pepe',telefono:'600111222'},R);
const t1=d.mesas.find(m=>m.nombre==='T1').id, t2=d.mesas.find(m=>m.nombre==='T2').id;
d=T.guardarReserva(B,{fecha:'2026-12-12',turno:'Cena',hora:'21:30',personas:2,nombre:'Ana',telefono:'611222333',mesas:[t1,t2]},R);
const ana=d.reservas.find(r=>r.nombre==='Ana'), pepe=d.reservas.find(r=>r.nombre==='Pepe');
let r=ok('ordenador con impresora apagada: no apunta',()=>T.enviarAImpresora(A,[ana.id],{soloSiConectada:true}));
if(r.enviado){fallos++;console.log('FALLO debería no apuntar');}
r=ok('móvil con impresora apagada: apunta',()=>T.enviarAImpresora(B,[ana.id,pepe.id],{soloSiConectada:false}));
console.log('   ',JSON.stringify(r));
debeFallar('sin permiso no envía',()=>T.enviarAImpresora(N,[ana.id]),'permiso');
r=ok('la impresora recoge',()=>T.tomarImpresiones(A));
console.log('    trabajos',r.trabajos.length,'tickets',r.trabajos[0]&&r.trabajos[0].reservas.map(x=>x.nombre).join(','),'(Pepe sin mesa no sale) mesas',r.mesas&&r.mesas.length);
if(!(r.trabajos.length===1&&r.trabajos[0].reservas.length===1)){fallos++;console.log('FALLO trabajos');}
r=ok('segunda vuelta vacía (no repite)',()=>T.tomarImpresiones(A)); if(r.trabajos.length){fallos++;console.log('FALLO repite');}
r=ok('con impresora conectada',()=>T.enviarAImpresora(A,[ana.id],{soloSiConectada:true})); if(!r.enviado||!r.conectada){fallos++;console.log('FALLO conectada',JSON.stringify(r));}
// caducado
S.Impresiones.push(['Iviejo',new Date(Date.now()-13*3600e3),'Admin',ana.id,'Pendiente','']); C['impresion_pendiente']='1';
r=T.tomarImpresiones(A); console.log('    con uno viejo: trabajos',r.trabajos.length,'| estados',S.Impresiones.slice(1).map(f=>f[4]).join(','));
if(r.trabajos.length!==1){fallos++;console.log('FALLO caducado');}
// programa de Windows con clave
debeFallar('clave mala',()=>T.tomarImpresiones({impresora:'x'}),'clave');
P.TOKEN_IMPRESORA='clave-de-prueba-123';
debeFallar('clave equivocada',()=>T.tomarImpresiones({impresora:'otra'}),'clave');
T.enviarAImpresora(B,[ana.id]);
r=ok('con la clave recoge',()=>T.tomarImpresiones({impresora:'clave-de-prueba-123'}));
console.log('    ticket:',JSON.stringify(r.trabajos[0]&&r.trabajos[0].tickets[0]));
if(!(r.trabajos[0]&&r.trabajos[0].tickets[0].mesa==='Mesa T1-T2'&&r.trabajos[0].tickets[0].fecha==='Sábado, 12 de diciembre')){fallos++;console.log('FALLO líneas');}
console.log('   hoja Impresiones:',S.Impresiones[0].join(' | '));
console.log(fallos ? fallos+' FALLOS' : 'TODO BIEN'); process.exit(fallos?1:0);
