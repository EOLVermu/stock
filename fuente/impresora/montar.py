# Monta el zip para el ordenador de la impresora: python3 montar.py CLAVE  (desde fuente/impresora)
# La CLAVE es la de Propiedades del script (TOKEN_IMPRESORA). No se guarda en el repositorio.
import sys, zipfile
API = 'https://script.google.com/macros/s/AKfycby8EZUeAZkRSVIvwKjsK8W-A4bT4zSrq8WIbQKHNKjRRf1UMNfkBizxOifVOU_Ubgq4/exec'
t = open('plantilla.ps1', encoding='utf-8').read()
t = t.replace('__API__', API).replace('__CLAVE__', sys.argv[1]).replace('__QR__', open('qr.b64').read()).replace('__ICO__', open('ico.b64').read())
with zipfile.ZipFile('Impresora El Otro Lado.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('Impresora El Otro Lado/ImpresoraOtroLado.ps1', '﻿' + t.replace('\r\n', '\n').replace('\n', '\r\n'))
    for f in ('Instalar impresora.bat', 'Desinstalar impresora.bat'):
        z.write(f, 'Impresora El Otro Lado/' + f)
print('Impresora El Otro Lado.zip')
