# El Otro Lado · App de stock — contexto para seguir trabajando

App web de control de stock, pedidos, recepción, precios y caja para **El Otro Lado · Gastro Vermutería** (Elda). Dueño del proyecto: Edu (edu.coloma.m@gmail.com). Todo está en la cuenta de Google del bar **elotroladovermuteria@gmail.com**.

## Dónde está cada cosa

| Pieza | Dónde |
|---|---|
| App para el equipo (pantalla) | https://eolvermu.github.io/stock/ — repo GitHub **EOLVermu/stock** (`index.html`, GitHub Pages desde `main` / raíz) |
| Servidor y datos | Proyecto Apps Script «El Otro Lado - App de stock», ID `1SsHejApxTsH5YFXYOoRaVOn5CBm41MM8tbfQwdwzVusCnfjpkHURZEVw` (cuenta del bar) |
| Implementación web (siempre la misma, se actualiza con «Versión nueva») | `https://script.google.com/macros/s/AKfycby8EZUeAZkRSVIvwKjsK8W-A4bT4zSrq8WIbQKHNKjRRf1UMNfkBizxOifVOU_Ubgq4/exec` — ejecutar como el bar, acceso «Cualquier usuario» |
| Base de datos | Hoja «Stock El Otro Lado», ID `1K378o0x8F9gB85gD-R1UYW1zYJfPd1Afa3bOeSR52xU` (Drive del bar). Pestañas: Productos, Proveedores, Usuarios, Inventario, Pedidos, Precios, Caja, Config, Mesas, Reservas |
| Código fuente | `fuente/` en este repo: `build/app.html` (pantalla, con `__LOGO__` y `__API_URL__`), `build/build.py` (genera `out/Index.html` y `out/demo.html`), `out/Code.gs` (servidor) |
| Facturas 3T 2026 | Drive del bar «Mi unidad/DOCUMENTOS DE EMPRESA/3º TRIMESTRE 2026/Más» (ya procesadas) |

## Cómo está hecha

- **Code.gs**: columnas buscadas por nombre de cabecera; `asegurar_()` crea pestañas/columnas que falten; `LockService.getScriptLock()` (no el de documento: el script es independiente). Cada llamada lleva `{nombre, pin}` y `auth_()` lo comprueba; errores con prefijo `SESION:` devuelven a la pantalla de entrada.
- **API**: `doPost` recibe `{fn, args}` (texto JSON, `Content-Type: text/plain`) y solo permite las funciones del objeto `API_`. La pantalla de GitHub llama así, con `credentials:'omit'` (evita el fallo de Google con varias cuentas abiertas). Dentro de Google usa `google.script.run`.
- **Funciones**: entrar, guardarObservaciones, obtenerDatos, guardarRecuento, guardarCantidades, marcarPedidoHecho, recepcionarPedido, guardarCaja, actualizarPrecio, guardarPdf, guardarUsuario, guardarProveedor, guardarProducto, eliminarProducto, eliminarProveedor, obtenerReservas, guardarReserva, asignarMesas.
- **Seguridad**: PIN de 6 cifras administradores y 4 básicos; cada PIN es único (guardarUsuario no deja repetirlo). La entrada es **solo con PIN** (no se muestran nombres): `entrar({pin})` busca al usuario por PIN; entra sola con 6 cifras y con botón «Entrar» con 4. 10 fallos seguidos bloquean la entrada 5 min; en el resto de llamadas (`{nombre, pin}`) 5 fallos bloquean ese nombre 15 min (CacheService).
- **Roles**: Básico → Almacén y Recepción. Administrador → además Pedido, Precios, Reservas, Caja y Administración.
- **Guardando**: mientras la app guarda algo en el servidor (cualquier función que no sea de solo lectura, y «Generar PDF editable» entero) la pantalla se bloquea con «Guardando… no toques nada» (`bloquear`/`desbloquear` en `server()`); los toques se ignoran. Además, `marcarPedidoHecho` rechaza un segundo pedido al mismo proveedor si ya hay uno «Pendiente» de hace menos de 2 minutos (toques repetidos o dos móviles a la vez). El 7/12 se borraron a mano los pedidos repetidos de Luga Sabores (30/11) y uno de Bodegas Villena (7/12, el de 7 productos).
- **Inactividad**: tras 5 minutos sin tocar la app (o con ella en segundo plano) la sesión se cierra y pide el PIN (`INACTIVIDAD_MS`, `mirarInactividad`). El recuento a medias de Almacén queda guardado en el aparato.
- **Pantalla**: proveedores y productos siempre en orden alfabético (`ordenarDatos` en la pantalla y `datos_` en el servidor; la columna «Orden» ya no se usa). El botón atrás del móvil hace lo mismo que la flecha de la app (cierra la hoja abierta, vuelve a la lista o al inicio) y nunca sale. Si hay cambios sin guardar (Almacén, Pedido, Recepción, Caja), la flecha y el botón atrás preguntan: «Seguir aquí», «Salir sin guardar» o «Guardar y salir» (`salirCon`). Flecha de volver arriba en las listas largas. «Borrar día» de Caja pide confirmación. Un producto con algo pendiente de recibir en un pedido abierto (o pedido después de su último recuento) no se vuelve a sugerir en Pedido (`enCamino`/`yaPedido` en `aPedir`); «Marcar como pedido» no admite toques repetidos (`S.marcando`). `render()` no redibuja mientras hay un dedo/ratón pulsando (`pulsando`/`renderPendiente`): así no se pierde el toque en un botón al salir de un campo (antes, escribir una cantidad y pulsar «Confirmar pedido» (antes «Sí, ya está pedido») no hacía nada). En Recepción cada pedido (en la lista y dentro) tiene «Recepcionar TODO»: pide confirmación y da por recibido completo todo lo pendiente (`recibirTodo`). Al pulsar «Copiar pedido», WhatsApp o Email, la tarjeta pasa sola a «Confirmar pedido / No» con un aviso (`S.enviados`); al salir de Pedido con pedidos enviados sin confirmar, pregunta «Salir sin confirmar» o «Confirmar (todos) y salir» (copiar el mensaje no apunta el pedido: así se perdió uno a Villena el 25/11). En Pedido cada línea lleva una ✕ que la quita del pedido (pone la cantidad a 0; se fija con «Guardar cantidades»). Arriba de Pedido hay un campo «Observaciones» general y compartido: se guarda al salir del campo en Config (clave `OBSERVACIONES_PEDIDO`, función `guardarObservaciones`) y sale arriba del PDF.
- **Precios**: sin IVA y con descuentos; cada producto lleva en Notas la factura de origen. Historial en la pestaña Precios.

## Reservas de mesas (administradores y básicos con permiso)

- Permiso: columna **Reservas** (SÍ) en la pestaña Usuarios; se marca en Administración → usuario → «Puede usar Reservas». El servidor lo comprueba con `auth_(cred, 'reservas')`. Desde 07/12/2026 lo tienen Roxana y Agustina.
- **Impresora a distancia**: «Imprimir» manda los tickets a la pestaña **Impresiones** (`enviarAImpresora`). El ordenador de la POS-80C abre `https://eolvermu.github.io/stock/?impresora` con «Impresora El Otro Lado.bat» (Chrome `--kiosk-printing`, perfil propio) y tras el PIN de alguien con permiso de Reservas queda en modo impresora: `tomarImpresiones` cada 15 s (10:00–1:00; si no, 2 min), lo marca Impreso y lo imprime sin diálogo. No caduca por inactividad. Un ordenador normal imprime él mismo si la impresora no está conectada (90 s sin preguntar); un móvil lo deja en cola (caduca a las 12 h). Pruebas: build/gs_impresion.js.
- **Programa de la impresora (Windows, zona del reloj)**: `fuente/impresora/` (plantilla.ps1 + Instalar/Desinstalar .bat; `python3 montar.py CLAVE` hace el zip). PowerShell + WinForms: icono en la bandeja, pregunta `tomarImpresiones` con `{impresora: CLAVE}` (sin PIN) y dibuja el ticket 80×80 con System.Drawing en la impresora que se llame POS-80 (o la predeterminada). Se instala en %LOCALAPPDATA%\ImpresoraOtroLado y arranca con un .vbs en la carpeta Inicio. La CLAVE está en Propiedades del script → TOKEN_IMPRESORA (puesta el 07/12/2026); NO va en el repo. Registro: %LOCALAPPDATA%\ImpresoraOtroLado\registro.txt.
- Hora a medida con flechas ▲▼ (hora y minutos de 5 en 5): el teclado numérico del móvil no tiene «:».

- **Pestaña Mesas**: ID (M17…), Zona, Mesa, Forma (cuadrada/redonda/barril), X, Y, Ancho, Alto (plano de 100 × 60 por zona), Plazas, Exterior (SÍ = «Fuera»), Reservable, Activa. Se rellena sola la primera vez con `MESAS_INICIALES_` (el plano del TPV: Barra B1–B10, Sala 1/2/3/2-BIS, Terraza T1–T19). El plano se cambia editando esta pestaña. En la app las zonas se agrupan en **Dentro** (Barra arriba, Sala debajo) y **Fuera** (Terraza).
- **Pestaña Reservas**: ID, Fecha, Turno (Comida/Cena), Hora, Personas, Preferencia (Dentro/Fuera/Indiferente), Nombre, Teléfono, Notas, Mesas (IDs separados por comas), Estado (Confirmada/Llegó/No vino/Cancelada), Creada por/Creada, Actualizado por/Actualizado. Cada mesa se reserva para todo el turno; el servidor no deja una mesa en dos reservas del mismo día y turno (`comprobarMesas_`). Cancelar o cambiar de día/turno sin mesas nuevas las libera.
- **Pantalla**: calendario del mes con personas por turno (☀/☾); día con Comida/Cena, resumen y sitios libres; plano del turno con cada reserva en su color; lista de reservas (Elegir/Cambiar mesas, Editar, Imprimir). «+ Nueva reserva»: calendario, turno, hora, personas, dónde, **plano para elegir y juntar mesas** («Sugerir mesa»), nombre, teléfono (obligatorio), notas. «Repartir mesas» coloca las que no tienen mesa (grupos grandes primero, su preferencia, junta mesas casi pegadas de la misma zona; taburetes de 1 sitio solo si no hay mesa) y enseña el resultado antes de guardar. «Imprimir reservas del turno»: un ticket de **80 × 80 mm** por reserva (`@page{size:80mm 80mm}`): RESERVADO, «Mesa T5-T6» con todas sus mesas, nombre (la letra baja si es largo), día, turno, hora, personas y abajo el QR de Instagram (`QR_INSTAGRAM`, SVG fijo de https://www.instagram.com/elotrolado_vermuteria/) con «Síguenos en Instagram». Cabe en el soporte impreso en 3D de 80 mm (ranura de 1 mm, 80 mm entre ranuras, apoyo a 23 mm, postes de 103 mm) con `window.print()`; en el PC del bar se elige la impresora de tickets POS-80C.
- **Pruebas**: `node build/gs_reservas.js` (desde `fuente/build`, hoja simulada). La demo (`out/demo.html`) trae reservas de ejemplo alrededor de hoy.

## Cómo se publica un cambio

1. Editar `fuente/build/app.html` y/o `fuente/out/Code.gs`; `python3 build/build.py` (desde `fuente/`).
2. Probar: `node build/gs_test7b.js` (servidor simulado), Playwright sobre `out/demo.html` (usuarios demo: Admin 123456, Lucía 1111, Marta 2222).
3. Apps Script: en el editor (navegador de la app, cuenta del bar = `/u/1/`), sustituir el contenido de `Código.gs` / `Index.html` con `monaco.editor.getModels()[i].setValue(...)`; para cambios pequeños aplicar pares viejo→nuevo y comprobar SHA-256. Guardar e **Implementar → Gestionar implementaciones → lápiz → Versión nueva → Implementar** (mismo enlace).
4. GitHub: `python3 build/github.py` (desde `fuente/`) genera `index.html` del repo a partir de `out/Index.html`: pone la URL de la implementación, la cabecera `<!doctype html>…` y lo necesario para instalarla como app. Commit y push (autor `Claude <noreply@anthropic.com>`).
   - El `index.html` del repo lleva además, tras `<title>`, los `<link rel="manifest">`, iconos y metas `mobile-web-app-capable`, y al final el `<script>` que registra `sw.js`. Así Chrome lo instala como app (icono del logo, pantalla completa). Archivos: `manifest.webmanifest`, `sw.js`, `iconos/` (se generan con `python3 build/iconos.py` desde `fuente/`).
5. Para tocar datos en bloque: añadir una función temporal al Code.gs, ejecutarla desde el editor y borrarla después.

## Usuarios

Administradores: Edu, Cristy, Miguel (PIN de 6). Básicos: Agustina, Rosana (PIN de 4). «Admin» desactivado. Los PIN no se guardan aquí.

## Pendiente

- Archivar la implementación vieja de la cuenta personal de Edu (enlace `AKfycby0VO…`).
- 58 productos sin precio (no salían en las facturas del 3T): Nicolás y Valero (salvo focaccia y cochinita), cervezas de Bodegas Ruiz, artesanas de Villena, Uriarte, Disvalero, Gil Family, Anforae, Jesús Latas…
- Datos de contacto vacíos: Bodegas Ruiz, Bodegas Nogueras, Uriarte, Disvalero, Gil Family, Anforae, Jesús Latas.
