# Impresora de tickets de El Otro Lado
# Vive en la zona del reloj de Windows. Cada pocos segundos pregunta a la app si hay tickets de
# reservas que imprimir y los saca por la POS-80C (80 x 80 mm), sin ventanas ni PIN.
# Clic derecho en el icono: ticket de prueba, ver registro o cerrar.
# Con -Comprobar no se queda en la bandeja: revisa todo, lo escribe en pantalla y termina.
param([switch]$Comprobar)

$Api = '__API__'
$Clave = '__CLAVE__'

$ErrorActionPreference = 'Stop'
$Carpeta = Join-Path $env:LOCALAPPDATA 'ImpresoraOtroLado'
$Registro = Join-Path $Carpeta 'registro.txt'
New-Item -ItemType Directory -Force -Path $Carpeta | Out-Null


Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Anotar([string]$texto) {
  try {
    if ((Test-Path $Registro) -and (Get-Item $Registro).Length -gt 512KB) {
      Get-Content $Registro -Encoding UTF8 | Select-Object -Last 500 | Set-Content $Registro -Encoding UTF8
    }
    Add-Content -Path $Registro -Value ('{0:dd/MM/yyyy HH:mm:ss}  {1}' -f (Get-Date), $texto) -Encoding UTF8
  } catch { }
}

function Decir([string]$t) { if ($Comprobar) { Write-Host $t } ; Anotar $t }
trap { Decir ('ERROR al arrancar: ' + $_.Exception.Message + ' (línea ' + $_.InvocationInfo.ScriptLineNumber + ')'); if ($Comprobar) { exit 1 } ; break }

# Solo una copia a la vez (la comprobación no cuenta)
if (-not $Comprobar) {
  $nueva = $false
  $script:mutex = [System.Threading.Mutex]::new($true, 'Local\ImpresoraElOtroLado', [ref]$nueva)
  if (-not $nueva) { Anotar 'Ya había una copia en marcha; esta se cierra.'; exit }
}

function Imagen([string]$b64) {
  $ms = New-Object System.IO.MemoryStream(, [Convert]::FromBase64String($b64))
  return $ms
}
$QR = [System.Drawing.Image]::FromStream((Imagen '__QR__'))
try { $ImagenIcono = New-Object System.Drawing.Icon((Imagen '__ICO__')) }
catch { Anotar ('Icono propio no válido, uso el de Windows: ' + $_.Exception.Message); $ImagenIcono = [System.Drawing.SystemIcons]::Application }

# La POS-80C si está instalada; si no, la impresora predeterminada
function NombreImpresora {
  foreach ($p in [System.Drawing.Printing.PrinterSettings]::InstalledPrinters) { if ($p -match 'POS[- ]?80') { return $p } }
  return (New-Object System.Drawing.Printing.PrinterSettings).PrinterName
}

# Papel: el formulario «80 x 80» si se ha creado en Windows; si no, el rollo continuo más largo
# (en las POS-80 el papel largo corta donde acaba lo impreso).
function ElegirPapel($ajustes) {
  $mejor = $null
  foreach ($p in $ajustes.PaperSizes) {
    if ($p.PaperName -match '80\s*[x×]\s*80') { return $p }
    if (-not $mejor -or $p.Height -gt $mejor.Height) { $mejor = $p }
  }
  return $mejor
}

function TamNombre([string]$t) {
  if ($t.Length -le 13) { return 22 } elseif ($t.Length -le 18) { return 18 } elseif ($t.Length -le 26) { return 15 } else { return 12 }
}

# Un ticket de 80 x 80 mm, igual que el de la app
function Dibujar($g, $anchoUtil, $t) {
  $g.PageUnit = [System.Drawing.GraphicsUnit]::Millimeter
  $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
  $negro = [System.Drawing.Brushes]::Black
  $centro = New-Object System.Drawing.StringFormat
  $centro.Alignment = [System.Drawing.StringAlignment]::Center
  $centro.Trimming = [System.Drawing.StringTrimming]::EllipsisWord
  # Se dibuja dentro de lo que la impresora puede imprimir (en la POS-80C, 72 mm de los 80)
  $izq = 1.0; $ancho = [Math]::Max(60.0, $anchoUtil - 2.0); $y = 2.0
  $pt = [System.Drawing.GraphicsUnit]::Point
  $grueso = New-Object System.Drawing.Pen([System.Drawing.Color]::Black, 0.5)

  $f = New-Object System.Drawing.Font('Arial', 19, [System.Drawing.FontStyle]::Bold, $pt)
  $alto = $g.MeasureString('RESERVADO', $f).Height
  $g.DrawLine($grueso, $izq, $y, $izq + $ancho, $y)
  $g.DrawString('RESERVADO', $f, $negro, (New-Object System.Drawing.RectangleF($izq, ($y + 0.8), $ancho, $alto)), $centro)
  $y += $alto + 1.6
  $g.DrawLine($grueso, $izq, $y, $izq + $ancho, $y)

  $tm = [Math]::Min(15, (TamNombre $t.mesa) - 2)
  $f = New-Object System.Drawing.Font('Arial', $tm, [System.Drawing.FontStyle]::Bold, $pt)
  $y += 1.5; $alto = $g.MeasureString($t.mesa, $f, [int]$ancho).Height
  $g.DrawString($t.mesa, $f, $negro, (New-Object System.Drawing.RectangleF($izq, $y, $ancho, $alto)), $centro); $y += $alto

  $f = New-Object System.Drawing.Font('Arial', (TamNombre $t.nombre), [System.Drawing.FontStyle]::Bold, $pt)
  $linea = $g.MeasureString('Ag', $f).Height
  $alto = [Math]::Min($g.MeasureString($t.nombre, $f, [int]$ancho).Height, $linea * 2)
  $y += 1.2
  $g.DrawString($t.nombre, $f, $negro, (New-Object System.Drawing.RectangleF($izq, $y, $ancho, $alto)), $centro); $y += $alto + 0.8

  $f = New-Object System.Drawing.Font('Arial', 10, [System.Drawing.FontStyle]::Regular, $pt)
  foreach ($l in @($t.fecha, $t.detalle)) {
    $alto = $g.MeasureString($l, $f).Height
    $g.DrawString($l, $f, $negro, (New-Object System.Drawing.RectangleF($izq, $y, $ancho, $alto)), $centro); $y += $alto
  }

  # Pie: QR de Instagram
  $yq = [Math]::Max($y + 3.0, 80.0 - 4.0 - 20.0)
  $raya = New-Object System.Drawing.Pen([System.Drawing.Color]::Black, 0.25)
  $raya.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
  $g.DrawLine($raya, $izq, ($yq - 1.5), $izq + $ancho, ($yq - 1.5))
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
  $g.DrawImage($QR, $izq, $yq, 20.0, 20.0)
  $f1 = New-Object System.Drawing.Font('Arial', 10.5, [System.Drawing.FontStyle]::Bold, $pt)
  $f2 = New-Object System.Drawing.Font('Arial', 9, [System.Drawing.FontStyle]::Regular, $pt)
  $g.DrawString('Síguenos en Instagram', $f1, $negro, ($izq + 23), ($yq + 5))
  $g.DrawString('@elotrolado_vermuteria', $f2, $negro, ($izq + 23), ($yq + 10.5))
}

function Imprimir($tickets) {
  $script:pendientes = New-Object System.Collections.Queue
  foreach ($t in $tickets) { $script:pendientes.Enqueue($t) }
  if ($script:pendientes.Count -eq 0) { return }
  $doc = New-Object System.Drawing.Printing.PrintDocument
  try {
    $doc.PrinterSettings.PrinterName = NombreImpresora
    $doc.DocumentName = 'Reservas El Otro Lado'
    $doc.PrintController = New-Object System.Drawing.Printing.StandardPrintController   # sin aviso de «Imprimiendo»
    $papel = ElegirPapel $doc.PrinterSettings
    if ($papel) { $doc.DefaultPageSettings.PaperSize = $papel }
    $doc.DefaultPageSettings.Margins = New-Object System.Drawing.Printing.Margins(0, 0, 0, 0)
    $doc.add_PrintPage({
      param($s, $e)
      $anchoUtil = $e.PageSettings.PrintableArea.Width * 0.254   # centésimas de pulgada a mm
      if ($anchoUtil -lt 40) { $anchoUtil = 72.0 }
      Dibujar $e.Graphics $anchoUtil ($script:pendientes.Dequeue())
      $e.HasMorePages = $script:pendientes.Count -gt 0
    })
    $doc.Print()
  } finally { $doc.Dispose() }
}

function Aviso([string]$texto, [string]$tipo) {
  $script:bandeja.ShowBalloonTip(8000, 'Impresora El Otro Lado', $texto, [System.Windows.Forms.ToolTipIcon]::$tipo)
}

$script:fallos = 0
$script:ultimoError = ''
function Mirar {
  try {
    $cuerpo = '{"fn":"tomarImpresiones","args":[{"impresora":"' + $Clave + '"}]}'
    $resp = Invoke-WebRequest -Uri $Api -Method Post -Body ([System.Text.Encoding]::UTF8.GetBytes($cuerpo)) `
      -ContentType 'text/plain;charset=utf-8' -TimeoutSec 30 -UseBasicParsing
    $j = [System.Text.Encoding]::UTF8.GetString($resp.RawContentStream.ToArray()) | ConvertFrom-Json
    if (-not $j.ok) { throw [string]$j.error }
    if ($script:fallos -ge 3) { Aviso 'Conectada otra vez.' 'Info' }
    $script:fallos = 0; $script:ultimoError = ''
    $script:bandeja.Text = 'Impresora El Otro Lado: conectada (' + (Get-Date -Format 'HH:mm') + ')'
    foreach ($t in @($j.r.trabajos)) {
      $tk = @($t.tickets)
      try {
        Imprimir $tk
        Anotar ('Impreso (lo mandó ' + $t.pedidoPor + '): ' + (($tk | ForEach-Object { $_.mesa + ' ' + $_.nombre }) -join ', '))
      } catch {
        Anotar ('NO SE PUDO IMPRIMIR: ' + $_.Exception.Message + ' -> ' + (($tk | ForEach-Object { $_.nombre }) -join ', '))
        Aviso ('No se pudo imprimir: ' + $_.Exception.Message + '. Imprímelo desde la app.') 'Error'
      }
    }
  } catch {
    $m = $_.Exception.Message
    $script:fallos++
    $script:bandeja.Text = 'Impresora El Otro Lado: sin conexión'
    if ($m -ne $script:ultimoError) { Anotar ('Sin conexión: ' + $m); $script:ultimoError = $m }
    if ($script:fallos -eq 3) {
      if ($m -match 'clave') { Aviso 'La clave de la impresora no vale. Avisa a Edu.' 'Error' }
      else { Aviso ('No consigo conectar con la app: ' + $m) 'Warning' }
    }
  }
}

if ($Comprobar) {
  $imp = NombreImpresora
  Decir ('Impresora: ' + $imp)
  $ps = New-Object System.Drawing.Printing.PrinterSettings
  $ps.PrinterName = $imp
  if (-not $ps.IsValid) { Decir '  ¡OJO! Windows no encuentra esa impresora.' }
  else {
    $pap = ElegirPapel $ps
    Decir ('Papel que usaré: ' + $pap.PaperName)
    Decir ('Papeles del driver: ' + (($ps.PaperSizes | ForEach-Object { $_.PaperName }) -join ' | '))
  }
  try {
    # con una clave inventada: comprueba la conexión sin recoger tickets de verdad
    $cuerpo = '{"fn":"tomarImpresiones","args":[{"impresora":"comprobacion"}]}'
    $r = Invoke-WebRequest -Uri $Api -Method Post -Body ([System.Text.Encoding]::UTF8.GetBytes($cuerpo)) -ContentType 'text/plain;charset=utf-8' -TimeoutSec 30 -UseBasicParsing
    $txt = [System.Text.Encoding]::UTF8.GetString($r.RawContentStream.ToArray())
    if ($txt -match 'clave') { Decir 'Conexión con la app: OK' } else { Decir ('Conexión con la app: respuesta rara -> ' + $txt) }
  } catch { Decir ('Conexión con la app: FALLA -> ' + $_.Exception.Message) }
  Decir 'Comprobación terminada.'
  exit 0
}

# Icono de la zona del reloj
$script:bandeja = New-Object System.Windows.Forms.NotifyIcon
$script:bandeja.Icon = $ImagenIcono
$script:bandeja.Text = 'Impresora El Otro Lado: conectando...'
$menu = New-Object System.Windows.Forms.ContextMenuStrip
[void]$menu.Items.Add('Imprimir ticket de prueba', $null, {
  try {
    Imprimir @(@{ mesa = 'Mesa T5-T6'; nombre = 'Ticket de prueba'; fecha = 'Lunes, 7 de diciembre'; detalle = 'Cena · 21:00 · 4 personas' })
    Anotar 'Ticket de prueba'
  } catch { Aviso ('No se pudo imprimir: ' + $_.Exception.Message) 'Error' }
})
[void]$menu.Items.Add('Ver registro', $null, { if (Test-Path $Registro) { Start-Process notepad.exe $Registro } })
[void]$menu.Items.Add('-')
[void]$menu.Items.Add('Cerrar la impresora', $null, { $script:bandeja.Visible = $false; [System.Windows.Forms.Application]::Exit() })
$script:bandeja.ContextMenuStrip = $menu
$script:bandeja.Visible = $true

$reloj = New-Object System.Windows.Forms.Timer
$reloj.Interval = 2000
$reloj.add_Tick({
  $reloj.Stop()
  try { Mirar } finally {
    $h = (Get-Date).Hour
    $reloj.Interval = $(if ($h -ge 10 -or $h -lt 1) { 15000 } else { 120000 })   # de madrugada, cada 2 minutos
    $reloj.Start()
  }
})
$reloj.Start()
Anotar ('En marcha. Impresora: ' + (NombreImpresora))
[System.Windows.Forms.Application]::Run()
$script:bandeja.Dispose()
