import json, base64, random
src=open('build/app.html').read()
logo='data:image/jpeg;base64,'+base64.b64encode(open('build/logo_hd.jpg','rb').read()).decode()
app=src.replace('__LOGO__',logo)
open('out/Index.html','w').write(app)
# ---------- demo con datos de ejemplo
D=json.load(open('build/datos.json'))
random.seed(7)
UNI={'Bebida':'caja','Vino y vermut':'botella','Comida':'ud','Limpieza':'garrafa','Menaje':'paquete'}
PRE={'Bebida':(9,22),'Vino y vermut':(5,14),'Comida':(2,12),'Limpieza':(3,9),'Menaje':(2,6)}
prods=[]
from datetime import datetime, timedelta
now=datetime(2026,11,3,12)
for i,p in enumerate(D['productos'],1):
    cat=p['categoria']; mn=random.choice([1,2,2,3,4]); ideal=mn+random.choice([2,3,4,6])
    act=random.choice([0,1,mn,mn+1,mn+2,ideal,''])
    lo,hi=PRE[cat]
    prods.append(dict(id=f'P{i:03d}',nombre=p['producto'],proveedor=p['proveedor'],categoria=cat,unidad=UNI[cat],minimo=mn,ideal=ideal,actual=act,
      aPedir='',ultimaCuenta=(now-timedelta(days=random.choice([0,1,2,9]))).isoformat()+'Z' if act!='' else '',contadoPor=random.choice(['Lucía','Marta','Andrea']) if act!='' else '',
      activo=True,precio=round(random.uniform(lo,hi),2) if random.random()<.7 else '',precioFecha='',ultimoPedido='',notas=''))
provs=[dict(id=f'PR{i:02d}',nombre=s,activo=True,direccion='Pol. Ind. Ejemplo, nave 4' if s=='Bodegas Ruiz' else '',tipo=D['sup_cat'][s],contacto='',telefono='965 000 000' if s=='Bodegas Ruiz' else '',whatsapp='34600000000' if s in('Bodegas Ruiz','Dialsur') else '',
  email='pedidos@ejemplo.com' if s=='Bodegas Villena' else '',canal='Compra en tienda' if s=='Mercadona' else ('WhatsApp' if s in('Bodegas Ruiz','Dialsur') else ''),
  diaPedido='Lunes' if s in('Bodegas Ruiz','Dialsur') else '',diaReparto='',pedidoMinimo=100 if s=='Bodegas Ruiz' else '',orden=i,notas='') for i,s in enumerate(D['proveedores'],1)]
import datetime as _dt
pedidos=[dict(num='D1',proveedor='Bodegas Ruiz',fecha='2026-11-01T10:00:00Z',hechoPor='Admin',estado='Pendiente',
  lineas=[dict(id=p['id'],producto=p['nombre'],unidad=p['unidad'],cantidad=q,recibido=0) for p,q in zip([x for x in prods if x['proveedor']=='Bodegas Ruiz'][:4],[3,2,6,4])]),
  dict(num='D2',proveedor='Dialsur',fecha='2026-10-29T10:00:00Z',hechoPor='Admin',estado='Parcial',
  lineas=[dict(id=p['id'],producto=p['nombre'],unidad=p['unidad'],cantidad=q,recibido=r) for p,q,r in zip([x for x in prods if x['proveedor']=='Dialsur'][:3],[5,2,4],[5,0,1])])]
caja=[]
d0=_dt.date(2026,9,1)
while d0<_dt.date(2026,11,3):
    if d0.weekday()!=0:
        ef=round(random.uniform(180,520),2); ta=round(random.uniform(400,1400),2)
        caja.append(dict(fecha=d0.isoformat(),efectivo=ef,tarjeta=ta,total=round(ef+ta,2),notas='',por='Admin'))
    d0+=_dt.timedelta(days=1)
datos=dict(pedidos=pedidos,caja=caja,proveedores=provs,productos=prods,config={'MENSAJE_PEDIDO':'Hola{contacto}, somos El Otro Lado. Os pasamos el pedido:\n{lineas}\n¡Gracias!','ASUNTO_EMAIL':'Pedido El Otro Lado - {fecha}'})
mock='''<script>
/* DEMO: simula el servidor de Google con datos de ejemplo en memoria */
window.DEMO_DATOS = %s;
(function(){
  const D = window.DEMO_DATOS;
  const U = [{nombre:'Admin',pin:'123456',rol:'Administrador',activo:true},{nombre:'Lucía',pin:'1111',rol:'Básico',activo:true},
             {nombre:'Marta',pin:'2222',rol:'Básico',activo:true},{nombre:'Andrea',pin:'3333',rol:'Básico',activo:true}];
  const num = v => (v === '' || v == null || isNaN(Number(v))) ? '' : Number(v);
  const norm = s => String(s||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');
  function auth(c, admin){ const u = U.find(x => c && norm(x.nombre) === norm(c.nombre));
    if (!u || !u.activo || u.pin !== String(c.pin)) throw new Error('SESION: Nombre o PIN incorrectos.');
    if (admin === 'reservas'){ if (u.rol !== 'Administrador' && !u.reservas) throw new Error('No tienes permiso para Reservas. Pídeselo a un administrador.'); }
    else if (admin && u.rol !== 'Administrador') throw new Error('Solo un administrador puede hacer esto.');
    return {nombre:u.nombre, rol:u.rol, reservas: u.rol === 'Administrador' || !!u.reservas}; }
  D.pedidos = D.pedidos || []; D.caja = D.caja || [];
  /* Reservas de ejemplo alrededor de hoy */
  const MESAS = [{"id": "M17", "zona": "Barra", "nombre": "B1", "forma": "redonda", "x": 4, "y": 19, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M19", "zona": "Barra", "nombre": "B2", "forma": "redonda", "x": 20, "y": 19, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M20", "zona": "Barra", "nombre": "B3", "forma": "redonda", "x": 30, "y": 19, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M21", "zona": "Barra", "nombre": "B4", "forma": "redonda", "x": 30, "y": 10, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M22", "zona": "Barra", "nombre": "B5", "forma": "redonda", "x": 30, "y": 1, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M23", "zona": "Barra", "nombre": "B7", "forma": "redonda", "x": 43, "y": 1, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M24", "zona": "Barra", "nombre": "B8", "forma": "redonda", "x": 52, "y": 1, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M25", "zona": "Barra", "nombre": "B9", "forma": "redonda", "x": 61, "y": 1, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M26", "zona": "Barra", "nombre": "B10", "forma": "redonda", "x": 70, "y": 1, "ancho": 8, "alto": 8, "plazas": 1, "exterior": false, "reservable": true}, {"id": "M05", "zona": "Sala", "nombre": "1", "forma": "cuadrada", "x": 7, "y": 15, "ancho": 10, "alto": 10, "plazas": 3, "exterior": false, "reservable": true}, {"id": "M06", "zona": "Sala", "nombre": "2", "forma": "cuadrada", "x": 24, "y": 15, "ancho": 10, "alto": 10, "plazas": 2, "exterior": false, "reservable": true}, {"id": "M07", "zona": "Sala", "nombre": "3", "forma": "cuadrada", "x": 40, "y": 15, "ancho": 10, "alto": 10, "plazas": 3, "exterior": false, "reservable": true}, {"id": "M27", "zona": "Sala", "nombre": "2-BIS", "forma": "cuadrada", "x": 24, "y": 5, "ancho": 10, "alto": 10, "plazas": 3, "exterior": false, "reservable": true}, {"id": "M10", "zona": "Terraza", "nombre": "T1", "forma": "cuadrada", "x": 5, "y": 25, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M11", "zona": "Terraza", "nombre": "T2", "forma": "cuadrada", "x": 16, "y": 25, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M12", "zona": "Terraza", "nombre": "T3", "forma": "cuadrada", "x": 27, "y": 25, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M13", "zona": "Terraza", "nombre": "T4", "forma": "cuadrada", "x": 38, "y": 25, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M14", "zona": "Terraza", "nombre": "T17", "forma": "barril", "x": 4, "y": 45, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M15", "zona": "Terraza", "nombre": "T18", "forma": "barril", "x": 18, "y": 45, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M16", "zona": "Terraza", "nombre": "T5", "forma": "cuadrada", "x": 64, "y": 25, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M28", "zona": "Terraza", "nombre": "T8", "forma": "cuadrada", "x": 77, "y": 25, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M29", "zona": "Terraza", "nombre": "T9", "forma": "cuadrada", "x": 89, "y": 25, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M30", "zona": "Terraza", "nombre": "T6", "forma": "cuadrada", "x": 64, "y": 12, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M31", "zona": "Terraza", "nombre": "T7", "forma": "cuadrada", "x": 77, "y": 12, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M32", "zona": "Terraza", "nombre": "T10", "forma": "cuadrada", "x": 89, "y": 12, "ancho": 8, "alto": 8, "plazas": 4, "exterior": true, "reservable": true}, {"id": "M33", "zona": "Terraza", "nombre": "T11", "forma": "barril", "x": 4, "y": 2, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M34", "zona": "Terraza", "nombre": "T12", "forma": "barril", "x": 14, "y": 2, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M35", "zona": "Terraza", "nombre": "T13", "forma": "barril", "x": 24, "y": 2, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M36", "zona": "Terraza", "nombre": "T14", "forma": "barril", "x": 34, "y": 2, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M37", "zona": "Terraza", "nombre": "T15", "forma": "barril", "x": 44, "y": 2, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M38", "zona": "Terraza", "nombre": "T16", "forma": "barril", "x": 54, "y": 2, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}, {"id": "M39", "zona": "Terraza", "nombre": "T19", "forma": "barril", "x": 1, "y": 13, "ancho": 8, "alto": 8, "plazas": 2, "exterior": true, "reservable": true}];
  const d0 = new Date(), dia = n => { const d = new Date(d0.getFullYear(), d0.getMonth(), d0.getDate() + n); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  const R0 = (n, turno, hora, personas, preferencia, nombre, telefono, mesas, notas) => ({ id: 'R' + Math.random().toString(36).slice(2, 8), fecha: dia(n), turno, hora, personas, preferencia, nombre, telefono, notas: notas || '', estado: 'Confirmada', mesas: mesas || [] });
  const RES = [
    R0(0, 'Cena', '21:00', 4, 'Fuera', 'Pepe García', '600 111 222', ['M10'], 'Celebran un cumpleaños'),
    R0(0, 'Cena', '21:30', 6, 'Fuera', 'Familia Navarro', '611 222 333', ['M30', 'M16']),
    R0(0, 'Cena', '21:00', 3, 'Dentro', 'Ana Belén', '622 333 444', [], 'Una persona celíaca'),
    R0(0, 'Cena', '22:00', 8, 'Indiferente', 'Cena de empresa', '633 444 555'),
    R0(0, 'Comida', '14:00', 2, 'Dentro', 'Rosa', '644 555 666', ['M06']),
    R0(1, 'Comida', '14:30', 5, 'Fuera', 'Javi Martínez', '655 666 777'),
    R0(2, 'Cena', '21:00', 10, 'Indiferente', 'Cumpleaños Lucía', '666 777 888', [], 'Traen tarta'),
    R0(4, 'Cena', '20:30', 2, 'Dentro', 'Marta y Raúl', '677 888 999')];
  function resDe(rg){ return JSON.parse(JSON.stringify({ mesas: MESAS, reservas: RES.filter(r => r.fecha >= rg.desde && r.fecha <= rg.hasta), desde: rg.desde, hasta: rg.hasta })); }
  function datos(u){ const x = JSON.parse(JSON.stringify(D)); x.usuario = u;
    x.pedidos = x.pedidos.filter(p => p.estado === 'Pendiente' || p.estado === 'Parcial');
    if (u.rol === 'Administrador') x.usuarios = U.map(v => ({nombre:v.nombre, rol:v.rol, activo:v.activo, tienePin:!!v.pin, reservas:!!v.reservas}));
    else { x.productos = x.productos.filter(p => p.activo !== false).map(p => { delete p.precio; return p; }); delete x.config; delete x.caja; }
    return x; }
  const api = {
    usuariosPublicos(){ return U.filter(u => u.activo).map(u => ({ nombre: u.nombre, largo: String(u.pin).length })); },
    entrar(c){ let u;
      if (c && c.nombre) u = auth(c);
      else { const q = U.filter(x => x.activo && x.pin === String(c && c.pin)); if (q.length !== 1) throw new Error('SESION: PIN incorrecto.'); u = {nombre:q[0].nombre, rol:q[0].rol, reservas: q[0].rol === 'Administrador' || !!q[0].reservas}; }
      return {usuario:u, datos:datos(u)}; },
    obtenerDatos(c){ return datos(auth(c)); },
    guardarRecuento(c, pl){ const u = auth(c), now = new Date().toISOString();
      pl.items.forEach(it => { const p = D.productos.find(x => x.id === it.id); if (!p) return;
        if (it.actual !== '') { p.actual = num(it.actual); p.ultimaCuenta = now; p.contadoPor = u.nombre; }
        if ('aPedir' in it) p.aPedir = num(it.aPedir); }); return datos(u); },
    guardarCantidades(c, pl){ const u = auth(c, true); pl.items.forEach(it => { const p = D.productos.find(x => x.id === it.id); if (p) p.aPedir = num(it.aPedir); }); return datos(u); },
    marcarPedidoHecho(c, pl){ const u = auth(c, true), now = new Date().toISOString();
      const ped = { num: 'D' + Date.now(), proveedor: pl.proveedor, fecha: now, hechoPor: u.nombre, estado: 'Pendiente', lineas: [] };
      pl.items.forEach(it => { const p = D.productos.find(x => x.id === it.id); if (p){ p.aPedir = ''; p.ultimoPedido = now; ped.lineas.push({ id: p.id, producto: p.nombre, unidad: p.unidad, cantidad: Number(it.cantidad), recibido: 0 }); } });
      if (ped.lineas.length) D.pedidos.push(ped); return datos(u); },
    recepcionarPedido(c, pl){ const u = auth(c); if (pl.cerrar && u.rol !== 'Administrador') throw new Error('Solo un administrador puede cerrar un pedido con faltas.');
      const ped = D.pedidos.find(p => p.num === pl.num && (p.estado === 'Pendiente' || p.estado === 'Parcial')); if (!ped) throw new Error('Este pedido ya no está pendiente.');
      let algo = false; (pl.lineas || []).forEach(l => { const ln = ped.lineas.find(x => x.id === l.id); const q = Number(l.cantidad) || 0; if (ln && q > 0){ algo = true; ln.recibido += q;
        const p = D.productos.find(x => x.id === l.id); if (p){ p.actual = (p.actual === '' ? 0 : p.actual) + q; p.ultimaCuenta = new Date().toISOString(); p.contadoPor = u.nombre; } } });
      const completo = ped.lineas.every(l => l.recibido >= l.cantidad);
      if (!algo && !completo && !pl.cerrar) throw new Error('No has marcado nada como recibido.');
      ped.estado = completo ? 'Completo' : pl.cerrar ? 'Cerrado con faltas' : 'Parcial'; return datos(u); },
    guardarObservaciones(c, t){ const u = auth(c, true); D.config.OBSERVACIONES_PEDIDO = String(t || ''); return datos(u); },
    guardarCaja(c, pl){ const u = auth(c, true); const i = D.caja.findIndex(x => x.fecha === pl.fecha);
      if (pl.efectivo === '' && pl.tarjeta === ''){ if (i >= 0) D.caja.splice(i, 1); return datos(u); }
      const ef = Number(pl.efectivo) || 0, ta = Number(pl.tarjeta) || 0;
      const r = { fecha: pl.fecha, efectivo: ef, tarjeta: ta, total: Math.round((ef + ta) * 100) / 100, notas: pl.notas || '', por: u.nombre };
      if (i >= 0) D.caja[i] = r; else D.caja.push(r); return datos(u); },
    actualizarPrecio(c, pl){ const u = auth(c, true); const p = D.productos.find(x => x.id === pl.id); if (p){ p.precio = num(pl.precio); p.precioFecha = new Date().toISOString(); } return datos(u); },
    guardarPdf(c){ auth(c, true); return { url: '', nombre: 'demo.pdf' }; },
    guardarUsuario(c, o){ const yo = auth(c, true);
      if (!o.nombre) throw new Error('Falta el nombre.');
      const largo = o.rol === 'Administrador' ? 6 : 4;
      if (o.pin && !new RegExp('^\\\\d{' + largo + '}$').test(o.pin)) throw new Error('El PIN tiene que tener ' + largo + ' números.');
      if (U.some(x => norm(x.nombre) === norm(o.nombre) && norm(x.nombre) !== norm(o.original))) throw new Error('Ya existe un usuario con ese nombre.');
      const restantes = U.filter(x => x.rol === 'Administrador' && x.activo && norm(x.nombre) !== norm(o.original)).length;
      if (!restantes && (o.rol !== 'Administrador' || o.activo === false)) throw new Error('Tiene que quedar al menos un administrador activo.');
      let u = U.find(x => norm(x.nombre) === norm(o.original));
      if (!u){ if (!o.pin) throw new Error('Pon un PIN de ' + largo + ' números para el usuario nuevo.'); u = {}; U.push(u); }
      Object.assign(u, {nombre:o.nombre, rol:o.rol, activo:o.activo !== false, reservas: o.rol !== 'Administrador' && !!o.reservas}); if (o.pin) u.pin = o.pin;
      const soyYo = norm(o.original) === norm(yo.nombre);
      return { datos: datos(soyYo ? {nombre:u.nombre, rol:u.rol, reservas: u.rol === 'Administrador' || u.reservas} : yo), cred: soyYo ? {nombre:u.nombre, pin:u.pin} : null }; },
    guardarProveedor(c, o){ const u = auth(c, true);
      if (!o.nombre) throw new Error('Falta el nombre del proveedor.');
      if (D.proveedores.some(x => norm(x.nombre) === norm(o.nombre) && x.id !== o.id)) throw new Error('Ya existe un proveedor con ese nombre.');
      let p = D.proveedores.find(x => x.id === o.id);
      if (!p){ p = {id:'PR' + String(D.proveedores.length + 1).padStart(2,'0')}; D.proveedores.push(p); }
      const antes = p.nombre;
      Object.assign(p, o, {id:p.id, whatsapp:String(o.whatsapp||'').replace(/\\D/g,''), pedidoMinimo:num(o.pedidoMinimo), orden:num(o.orden) === '' ? D.proveedores.length : num(o.orden)});
      if (antes && antes !== p.nombre) D.productos.forEach(x => { if (x.proveedor === antes) x.proveedor = p.nombre; });
      D.proveedores.sort((a,b) => (a.orden||999) - (b.orden||999)); return datos(u); },
    eliminarProducto(c, o){ const u = auth(c, true); const i = D.productos.findIndex(x => x.id === o.id); if (i < 0) throw new Error('Ese producto ya no existe.');
      if (D.pedidos.some(p => (p.estado === 'Pendiente' || p.estado === 'Parcial') && p.lineas.some(l => l.id === o.id))) throw new Error('No se puede eliminar: está en un pedido pendiente de recibir. Recíbelo o ciérralo antes.');
      D.productos.splice(i, 1); return datos(u); },
    eliminarProveedor(c, o){ const u = auth(c, true); const pv = D.proveedores.find(x => x.id === o.id); if (!pv) throw new Error('Ese proveedor ya no existe.');
      if (D.pedidos.some(p => (p.estado === 'Pendiente' || p.estado === 'Parcial') && p.proveedor === pv.nombre)) throw new Error('No se puede eliminar: ' + pv.nombre + ' tiene un pedido pendiente de recibir. Recíbelo o ciérralo antes.');
      D.productos = D.productos.filter(x => x.proveedor !== pv.nombre); D.proveedores = D.proveedores.filter(x => x !== pv); return datos(u); },
    guardarProducto(c, o){ const u = auth(c, true);
      if (!o.nombre) throw new Error('Falta el nombre del producto.');
      let p = D.productos.find(x => x.id === o.id);
      if (!p){ p = {id:'P' + String(D.productos.length + 1).padStart(3,'0'), actual:'', aPedir:'', ultimaCuenta:'', contadoPor:'', precioFecha:'', ultimoPedido:''}; D.productos.push(p); }
      Object.assign(p, o, {id:p.id}); return datos(u); },
    obtenerReservas(c, rg){ auth(c, 'reservas'); return resDe(rg); },
    reglaMesas(todas, fecha, turno){   // igual que comprobarMesas_ del servidor
      const por = {}; todas.filter(x => x.fecha === fecha && x.turno === turno && x.estado !== 'Cancelada').forEach(x => x.mesas.forEach(id => (por[id] = por[id] || []).push(x)));
      Object.keys(por).forEach(id => { const rs = por[id], n = 'La mesa ' + ((MESAS.find(m => m.id === id) || {}).nombre || id);
        if (rs.length < 2) return;
        if (rs.length > 2) throw new Error(n + ' ya está doblada (' + rs.slice(0, 2).map(r => r.nombre).join(' y ') + '): no caben más reservas en ella ese turno.');
        if (!rs[0].doblada && !rs[1].doblada) throw new Error(n + ' ya está en la reserva de ' + rs[0].nombre + '. Si queréis ponerlas a horas distintas, marca «Doblar mesa».');
        if (!rs[0].hora || !rs[1].hora) throw new Error('Para doblar ' + n.slice(3) + ' hace falta la hora de las dos reservas.');
        if (rs[0].hora === rs[1].hora) throw new Error(n + ' no se puede doblar a la misma hora (' + rs[0].hora + ').'); });
    },
    guardarReserva(c, r, rg){ auth(c, 'reservas');
      if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(r.fecha || '')) throw new Error('Elige el día.');
      if (!r.nombre || !String(r.nombre).trim()) throw new Error('Falta el nombre.');
      if (String(r.telefono || '').replace(/[^0-9]/g, '').length < 6) throw new Error('Falta el teléfono.');
      const x = { id: r.id || ('R' + Date.now()), fecha: r.fecha, turno: r.turno, hora: r.hora || '', personas: Math.round(Number(r.personas)) || 1,
        preferencia: r.preferencia || 'Indiferente', nombre: String(r.nombre).trim(), telefono: String(r.telefono).trim(), notas: r.notas || '', estado: r.estado || 'Confirmada', mesas: [], doblada: r.doblada === true };
      const antes = RES.find(y => y.id === r.id);
      const dadas = Array.isArray(r.mesas) ? r.mesas.slice() : null;
      if (antes) x.mesas = x.estado === 'Cancelada' ? [] : dadas || ((antes.fecha !== x.fecha || antes.turno !== x.turno) ? [] : antes.mesas);
      else x.mesas = x.estado === 'Cancelada' ? [] : dadas || [];
      this.reglaMesas(RES.filter(y => y.id !== x.id).concat([x]), x.fecha, x.turno);
      if (antes) Object.assign(antes, x); else RES.push(x);
      const o = resDe(rg); o.id = x.id; return o; },
    enviarAImpresora(c, ids, op){ const u = auth(c, 'reservas'); const conectada = Date.now() - (window.__impVista || 0) < 90000;
      if (op && op.soloSiConectada && !conectada) return { enviado: false, conectada: false };
      (window.__cola = window.__cola || []).push({ id: 'I' + Date.now(), pedidoPor: u.nombre, ids: ids.slice() }); return { enviado: true, conectada, tickets: ids.length }; },
    tomarImpresiones(c){ auth(c, 'reservas'); window.__impVista = Date.now(); const cola = window.__cola || []; window.__cola = [];
      const ts = cola.map(t => ({ id: t.id, pedidoPor: t.pedidoPor, reservas: t.ids.map(id => RES.find(r => r.id === id)).filter(r => r && r.estado !== 'Cancelada' && r.mesas.length) })).filter(t => t.reservas.length);
      return JSON.parse(JSON.stringify({ trabajos: ts, mesas: MESAS })); },
    asignarMesas(c, asg, rg){ auth(c, 'reservas');
      const prueba = RES.map(y => { const a = asg.find(b => b.id === y.id); return a ? Object.assign({}, y, { mesas: a.mesas.slice() }) : y; });
      asg.forEach(a => { const r = RES.find(y => y.id === a.id); if (!r) throw new Error('Una de las reservas ya no existe.'); this.reglaMesas(prueba, r.fecha, r.turno); });
      asg.forEach(a => { RES.find(y => y.id === a.id).mesas = a.mesas.slice(); }); return resDe(rg); }
  };
  function runner(ok, ko){
    return new Proxy({}, { get(_, k){
      if (k === 'withSuccessHandler') return f => runner(f, ko);
      if (k === 'withFailureHandler') return f => runner(ok, f);
      return (...a) => setTimeout(() => { try { ok && ok(api[k](...a)); } catch(e){ ko && ko(e); } }, 200);
    }});
  }
  window.google = { script: { run: runner() } };
})();
</script>
''' % json.dumps(datos,ensure_ascii=False)
banner='<div style="background:var(--info);color:#231E1F;font-size:13px;font-weight:600;text-align:center;padding:6px 16px">Demo con datos inventados. Entra como Admin (PIN 123456) o como Lucía (PIN 1111, usuario básico).</div>\n'
demo=app.replace('<div id="app">',banner+'<div id="app">',1).replace('<script src="https://cdnjs',mock+'<script src="https://cdnjs',1)
demo=demo.replace('<a href="${url}" download="${esc(nombre)}">Descargar</a></div>`;','En la app real se descarga y se guarda en vuestra carpeta de Drive.</div>`;')
open('out/demo.html','w').write(demo)
print(len(app)//1024,'KB app;',len(demo)//1024,'KB demo')
