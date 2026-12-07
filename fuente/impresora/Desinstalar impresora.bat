@echo off
rem Quita la impresora de tickets de El Otro Lado de este ordenador.
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.CommandLine -like '*ImpresoraOtroLado.ps1*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
del /Q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Impresora El Otro Lado.vbs" 2>nul
rmdir /S /Q "%LOCALAPPDATA%\ImpresoraOtroLado" 2>nul
echo La impresora de El Otro Lado ya no esta en este ordenador.
pause
