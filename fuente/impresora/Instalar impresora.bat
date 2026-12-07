@echo off
rem Instala la impresora de tickets de El Otro Lado en este ordenador:
rem se queda en la zona del reloj y arranca sola al encender Windows. No pide PIN.
setlocal
set "DEST=%LOCALAPPDATA%\ImpresoraOtroLado"
set "INICIO=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Impresora El Otro Lado.vbs"
if not exist "%~dp0ImpresoraOtroLado.ps1" (
  echo Falta ImpresoraOtroLado.ps1 en esta carpeta. Descomprime el zip entero y vuelve a probar.
  pause
  exit /b 1
)
echo Instalando la impresora de El Otro Lado...
rem Si ya estaba en marcha, se cierra para poner la version nueva
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.CommandLine -like '*ImpresoraOtroLado.ps1*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
if not exist "%DEST%" mkdir "%DEST%"
copy /Y "%~dp0ImpresoraOtroLado.ps1" "%DEST%\ImpresoraOtroLado.ps1" >nul
powershell -NoProfile -ExecutionPolicy Bypass -Command "Unblock-File -Path '%DEST%\ImpresoraOtroLado.ps1'"
> "%DEST%\iniciar.vbs" echo Set s = CreateObject("WScript.Shell") : s.Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ ^& s.ExpandEnvironmentStrings("%%LOCALAPPDATA%%") ^& "\ImpresoraOtroLado\ImpresoraOtroLado.ps1""", 0, False
copy /Y "%DEST%\iniciar.vbs" "%INICIO%" >nul
echo.
echo Comprobando...
powershell -NoProfile -ExecutionPolicy Bypass -File "%DEST%\ImpresoraOtroLado.ps1" -Comprobar
echo.
start "" wscript.exe "%DEST%\iniciar.vbs"
timeout /t 6 /nobreak >nul
echo Ultimas lineas del registro:
powershell -NoProfile -Command "if (Test-Path '%DEST%\registro.txt') { Get-Content '%DEST%\registro.txt' -Encoding UTF8 -Tail 4 } else { 'Sin registro: el programa no ha llegado a arrancar.' }"
echo.
echo Listo. Mira el icono "E" junto al reloj; si no lo ves, esta en la flecha de iconos ocultos.
echo Clic derecho en el icono: "Imprimir ticket de prueba".
echo.
pause
