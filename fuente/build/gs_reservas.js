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
eval(fs.readFileSync('../out/Code.gs','utf8')+';global.T={obtenerReservas,guardarReserva,asignarMesas,doPost,usuarios_,guardarUsuario,entrar}');
let fallos=0;
const ok=(nombre,f)=>{try{const r=f(); console.log('OK  ',nombre); return r;}catch(e){fallos++; console.log('FALLO',nombre,'→',e.message);}};
const debeFallar=(nombre,f,texto)=>{try{f(); fallos++; console.log('FALLO',nombre,'(no ha dado error)');}catch(e){ if(texto && !e.message.includes(texto)){fallos++; console.log('FALLO',nombre,'→ error inesperado:',e.message);} else console.log('OK  ',nombre,'→',e.message);}};
S.Usuarios.push(['Básica Uno','1111','Básico','SÍ'],['Básica Dos','2222','Básico','SÍ']);   // usuarias de prueba
const adm=T.usuarios_().find(u=>u.rol==='Administrador'&&u.activo&&u.pin), bas=T.usuarios_().find(u=>u.rol!=='Administrador'&&u.activo&&u.pin);
const A={nombre:adm.nombre,pin:adm.pin}, B=bas?{nombre:bas.nombre,pin:bas.pin}:null;
const R={desde:'2026-12-01',hasta:'2026-12-31'};
let d=ok('obtener (crea pestañas y copia el plano)',()=>T.obtenerReservas(A,R));
console.log('   mesas', d.mesas.length, 'reservables', d.mesas.filter(m=>m.reservable).length, 'fuera', d.mesas.filter(m=>m.exterior).length, '| reservas', d.reservas.length);
if (d.mesas.length!==32){fallos++; console.log('FALLO deberían ser 32 mesas');}
if (B) debeFallar('básico no puede',()=>T.obtenerReservas(B,R),'administrador');
debeFallar('sin teléfono',()=>T.guardarReserva(A,{fecha:'2026-12-12',turno:'Cena',personas:4,nombre:'Pepe'},R),'teléfono');
debeFallar('sin nombre',()=>T.guardarReserva(A,{fecha:'2026-12-12',turno:'Cena',personas:4,telefono:'600111222'},R),'nombre');
debeFallar('turno malo',()=>T.guardarReserva(A,{fecha:'2026-12-12',turno:'Merienda',personas:4,nombre:'P',telefono:'600111222'},R),'comida o cena');
d=ok('nueva reserva',()=>T.guardarReserva(A,{fecha:'2026-12-12',turno:'Cena',hora:'21:00',personas:4,preferencia:'Fuera',nombre:'Pepe García',telefono:'600 111 222',notas:'Una trona'},R));
const r1=d.id; const t1=d.mesas.find(m=>m.nombre==='T1').id, t2=d.mesas.find(m=>m.nombre==='T2').id, s1=d.mesas.find(m=>m.nombre==='1').id;
d=ok('otra reserva',()=>T.guardarReserva(A,{fecha:'2026-12-12',turno:'Cena',hora:'21:30',personas:6,preferencia:'Dentro',nombre:'Ana',telefono:'611222333'},R));
const r2=d.id;
d=ok('asignar mesas (juntar T1+T2)',()=>T.asignarMesas(A,[{id:r1,mesas:[t1,t2]},{id:r2,mesas:[s1]}],R));
console.log('   ', d.reservas.map(r=>r.nombre+':'+r.mesas.join('+')+' '+r.hora+' tel '+r.telefono).join(' | '));
debeFallar('misma mesa a dos reservas',()=>T.asignarMesas(A,[{id:r2,mesas:[s1,t2]}],R),'ya está en la reserva');
ok('la misma mesa otro turno sí',()=>{ const x=T.guardarReserva(A,{fecha:'2026-12-12',turno:'Comida',personas:2,nombre:'Luis',telefono:'622333444'},R); return T.asignarMesas(A,[{id:x.id,mesas:[t1]}],R); });
d=ok('editar sin tocar mesas las conserva',()=>T.guardarReserva(A,{id:r1,fecha:'2026-12-12',turno:'Cena',hora:'21:15',personas:5,preferencia:'Fuera',nombre:'Pepe García',telefono:'600111222'},R));
if (d.reservas.find(r=>r.id===r1).mesas.length!==2){fallos++; console.log('FALLO perdió las mesas');}
d=ok('cambiar de día quita las mesas',()=>T.guardarReserva(A,{id:r1,fecha:'2026-12-13',turno:'Cena',hora:'21:15',personas:5,preferencia:'Fuera',nombre:'Pepe García',telefono:'600111222'},R));
if (d.reservas.find(r=>r.id===r1).mesas.length!==0){fallos++; console.log('FALLO no quitó las mesas');}
d=ok('cancelar libera mesas',()=>T.guardarReserva(A,{id:r2,fecha:'2026-12-12',turno:'Cena',personas:6,nombre:'Ana',telefono:'611222333',estado:'Cancelada'},R));
if (d.reservas.find(r=>r.id===r2).mesas.length!==0){fallos++; console.log('FALLO cancelada con mesas');}
d=ok('nueva con mesas desde el formulario',()=>T.guardarReserva(A,{fecha:'2026-12-20',turno:'Cena',personas:2,nombre:'Bea',telefono:'633000111',mesas:[s1]},R));
if (d.reservas.find(r=>r.nombre==='Bea').mesas.join()!==s1){fallos++; console.log('FALLO no guardó la mesa del formulario');}
debeFallar('otra nueva con la misma mesa',()=>T.guardarReserva(A,{fecha:'2026-12-20',turno:'Cena',personas:2,nombre:'Carlos',telefono:'644000111',mesas:[s1]},R),'ya está en la reserva');
const b1=d.mesas.find(m=>m.nombre==='B1'); if(!b1.reservable){fallos++; console.log('FALLO la barra debería ser reservable');}
ok('por la API (doPost)',()=>{ const o=JSON.parse(T.doPost({postData:{contents:JSON.stringify({fn:'obtenerReservas',args:[A,R]})}})); if(!o.ok) throw new Error(o.error); return o; });
d=T.obtenerReservas(A,{desde:'2026-12-13',hasta:'2026-12-13'});
if (d.reservas.length!==1){fallos++; console.log('FALLO rango');}
console.log('   hoja Reservas:', S.Reservas.length-1, 'filas; cabecera:', S.Reservas[0].join(' | '));
// Permiso de Reservas para un básico
if (B){
  const otros=T.usuarios_().filter(u=>u.rol!=='Administrador'&&u.activo&&u.pin&&u.nombre!==B.nombre);
  ok('admin da permiso a '+B.nombre,()=>T.guardarUsuario(A,{original:B.nombre,nombre:B.nombre,rol:'Básico',activo:true,pin:'',reservas:true}));
  console.log('   cabecera Usuarios:', S.Usuarios[0].join(' | '));
  const e=ok('entrar devuelve el permiso',()=>T.entrar({pin:B.pin}));
  if (!e || !e.usuario.reservas){fallos++; console.log('FALLO entrar sin reservas:true');}
  ok('básico con permiso ve reservas',()=>T.obtenerReservas(B,R));
  ok('básico con permiso guarda',()=>T.guardarReserva(B,{fecha:'2026-12-20',turno:'Comida',hora:'14:00',personas:2,nombre:'Prueba básica',telefono:'600999888'},R));
  if (otros[0]) debeFallar('otro básico sigue sin permiso',()=>T.obtenerReservas({nombre:otros[0].nombre,pin:otros[0].pin},R),'permiso');
  debeFallar('básico con permiso no entra en cosas de admin',()=>T.guardarUsuario(B,{original:B.nombre,nombre:B.nombre,rol:'Administrador'}),'administrador');
  ok('quitar permiso',()=>T.guardarUsuario(A,{original:B.nombre,nombre:B.nombre,rol:'Básico',activo:true,pin:'',reservas:false}));
  debeFallar('sin permiso otra vez',()=>T.obtenerReservas(B,R),'permiso');
}
// Mesas dobladas
{
  const RG={desde:'2026-12-01',hasta:'2026-12-31'};
  let d=T.obtenerReservas(A,RG); const mT=n=>d.mesas.find(m=>m.nombre===n).id; const t9=mT('T9');
  d=ok('primera a las 19:30 en T9',()=>T.guardarReserva(A,{fecha:'2026-12-18',turno:'Cena',hora:'19:30',personas:2,nombre:'Primera',telefono:'600100100',mesas:[t9]},RG));
  debeFallar('segunda sin doblar',()=>T.guardarReserva(A,{fecha:'2026-12-18',turno:'Cena',hora:'22:00',personas:2,nombre:'Segunda',telefono:'600100200',mesas:[t9]},RG),'Doblar mesa');
  debeFallar('doblada a la misma hora',()=>T.guardarReserva(A,{fecha:'2026-12-18',turno:'Cena',hora:'19:30',personas:2,nombre:'Segunda',telefono:'600100200',mesas:[t9],doblada:true},RG),'misma hora');
  debeFallar('doblada sin hora',()=>T.guardarReserva(A,{fecha:'2026-12-18',turno:'Cena',hora:'',personas:2,nombre:'Segunda',telefono:'600100200',mesas:[t9],doblada:true},RG),'hora');
  d=ok('doblada a las 22:00',()=>T.guardarReserva(A,{fecha:'2026-12-18',turno:'Cena',hora:'22:00',personas:2,nombre:'Segunda',telefono:'600100200',mesas:[t9],doblada:true},RG));
  const seg=d.reservas.find(r=>r.nombre==='Segunda'); if(!seg||!seg.doblada){fallos++;console.log('FALLO no vuelve doblada');}
  console.log('   columna Doblada:', S.Reservas[0].includes('Doblada'), '| fila:', S.Reservas.find(f=>f[6]==='Segunda').slice(-1)[0]);
  debeFallar('tercera en la misma mesa',()=>T.guardarReserva(A,{fecha:'2026-12-18',turno:'Cena',hora:'23:00',personas:2,nombre:'Tercera',telefono:'600100300',mesas:[t9],doblada:true},RG),'ya está doblada');
  ok('editar la doblada (sin tocar mesas)',()=>T.guardarReserva(A,Object.assign({},seg,{notas:'cumple'}),RG));
  debeFallar('reparto que pisa la mesa',()=>T.asignarMesas(A,[{id:d.reservas.find(r=>r.nombre==='Primera').id,mesas:[t9,mT('T10')]}],RG).reservas&&T.guardarReserva(A,{fecha:'2026-12-18',turno:'Cena',hora:'21:00',personas:2,nombre:'Cuarta',telefono:'600100400',mesas:[mT('T10')]},RG),'ya está en la reserva');
}
console.log(fallos ? fallos+' FALLOS' : 'TODO BIEN'); process.exit(fallos?1:0);
