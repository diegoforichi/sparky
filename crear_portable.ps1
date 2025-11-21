Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$PSDefaultParameterValues = @{ "Invoke-WebRequest:TimeoutSec" = 600 } # 10 minutos de timeout

function Write-Step([string]$message, [string]$color = "Cyan") {
    Write-Host ""
    Write-Host ("=" * 70) -ForegroundColor $color
    Write-Host ("  " + $message) -ForegroundColor "Yellow"
    Write-Host ("=" * 70) -ForegroundColor $color
}

function Ensure-Directory([string]$path) {
    if (-not (Test-Path $path)) {
        New-Item -ItemType Directory -Path $path -Force | Out-Null
    }
}

function Get-OrDownload([string]$url, [string]$destination) {
    if (Test-Path $destination) {
        Write-Host "  - Cache OK: $(Split-Path $destination -Leaf)" -ForegroundColor Green
        return $destination
    }

    Write-Host "  - Descargando $(Split-Path $destination -Leaf)..." -ForegroundColor Cyan
    try {
        Invoke-WebRequest -Uri $url -OutFile $destination -UseBasicParsing
    } catch {
        throw "No se pudo descargar $url : $($_.Exception.Message)"
    }
    return $destination
}

function Expand-ZipFlatten([string]$zipPath, [string]$targetDir) {
    if (Test-Path $targetDir) {
        Remove-Item -Path $targetDir -Recurse -Force
    }
    $tempDir = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
    Expand-Archive -Path $zipPath -DestinationPath $tempDir -Force

    $entries = @(Get-ChildItem -LiteralPath $tempDir -Force)
    if ($entries.Count -eq 0) {
        New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
    } elseif ($entries.Count -eq 1 -and $entries[0].PSIsContainer) {
        Move-Item -Path $entries[0].FullName -Destination $targetDir -Force
    } else {
        New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
        foreach ($entry in $entries) {
            Move-Item -Path $entry.FullName -Destination $targetDir -Force
        }
    }

    Remove-Item -Path $tempDir -Recurse -Force
}

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$portableRoot = Join-Path $projectRoot "DIST_PORTABLE"
$portableAppDir = Join-Path $portableRoot "sparky_app"
$portableBinDir = Join-Path $portableAppDir "bin"
$cacheDir = Join-Path $projectRoot ".portable_cache"

$pythonZipUrl = "https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip"
$ffmpegZipUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
$ollamaInstallerUrl = "https://ollama.com/download/OllamaSetup.exe"

$pythonCache = Join-Path $cacheDir "python-3.11.9-embed-amd64.zip"
$ffmpegCache = Join-Path $cacheDir "ffmpeg-release-essentials.zip"
$ollamaTarget = Join-Path $portableBinDir "OllamaSetup.exe"

Write-Step "1) Preparando carpetas"
if (Test-Path $portableRoot) {
    Remove-Item -Path $portableRoot -Recurse -Force
}
Ensure-Directory $portableAppDir
Ensure-Directory $portableBinDir
Ensure-Directory $cacheDir

Write-Step "2) Copiando proyecto a carpeta portable (usando robocopy)"
$excludeTop = @(".git", ".github", ".idea", ".vscode", "DIST_PORTABLE", "build", "dist", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".portable_cache", "venv")

# Robocopy es mucho mas rapido para miles de archivos pequenos (venv)
$robologs = Join-Path $env:TEMP "sparky_robo.log"
foreach ($item in Get-ChildItem -LiteralPath $projectRoot -Force) {
    if ($excludeTop -contains $item.Name) { continue }
    
    $dest = Join-Path $portableAppDir $item.Name
    if ($item.PSIsContainer) {
        Write-Host "  - Copiando carpeta $($item.Name)..." -ForegroundColor Cyan
        # /E = subdirectorios vacíos, /NFL /NDL = menos logs, /MT = multithread
        robocopy $item.FullName $dest /E /NFL /NDL /MT:8 /R:1 /W:1 | Out-Null
    } else {
        Write-Host "  - Copiando archivo $($item.Name)..." -ForegroundColor Cyan
        Copy-Item -LiteralPath $item.FullName -Destination $dest -Force
    }
}

if ($LASTEXITCODE -ge 8) {
    Write-Host "Advertencia: Robocopy termino con codigo $LASTEXITCODE (algunos archivos pudieron fallar)" -ForegroundColor Yellow
} else {
    # Robocopy usa codigos < 8 para exito (1=copiado, 0=nada nuevo)
    $LASTEXITCODE = 0 
}

$logsToRemove = @(
    (Join-Path $portableAppDir "sparky.log"),
    (Join-Path $portableAppDir "server_output.log")
)
foreach ($logPath in $logsToRemove) {
    if (Test-Path $logPath) {
        Remove-Item -Path $logPath -Force
    }
}

Write-Step "3) Descargando artefactos portables"
Ensure-Directory (Join-Path $portableBinDir "ffmpeg")
Ensure-Directory (Join-Path $portableBinDir "python-embed")

Write-Host "  · Python embebido" -ForegroundColor White
$pythonZip = Get-OrDownload -url $pythonZipUrl -destination $pythonCache
Expand-ZipFlatten -zipPath $pythonZip -targetDir (Join-Path $portableBinDir "python-embed")

# Ajustar python-embed para soportar pip
$pthFile = Join-Path $portableBinDir "python-embed\python311._pth"
if (Test-Path $pthFile) {
    # Descomentar "import site" para que funcionen los paquetes instalados
    (Get-Content $pthFile) -replace "#import site", "import site" | Set-Content $pthFile
}

# Descargar get-pip.py e instalar pip en el entorno embebido
$getPipUrl = "https://bootstrap.pypa.io/get-pip.py"
$getPipPath = Join-Path $cacheDir "get-pip.py"
Get-OrDownload -url $getPipUrl -destination $getPipPath

Write-Host "  · Instalando dependencias en Python portable (esto demora)..." -ForegroundColor Cyan
$pyEmbed = Join-Path $portableBinDir "python-embed\python.exe"
& $pyEmbed $getPipPath --no-warn-script-location | Out-Null

# Instalar requirements.txt en el entorno embebido
$reqFile = Join-Path $projectRoot "requirements.txt"
& $pyEmbed -m pip install -r $reqFile --no-warn-script-location | Out-Null

# Limpiar pip cache del entorno embebido para ahorrar espacio
& $pyEmbed -m pip cache purge | Out-Null


Write-Host "  · FFmpeg essentials" -ForegroundColor White
$ffmpegZip = Get-OrDownload -url $ffmpegZipUrl -destination $ffmpegCache
Expand-ZipFlatten -zipPath $ffmpegZip -targetDir (Join-Path $portableBinDir "ffmpeg")

# Write-Host "  · Instalador de Ollama" -ForegroundColor White
# if (-not (Test-Path $ollamaTarget)) {
#    try {
#        Write-Host "  ...Descargando (puede tardar)..." -ForegroundColor Gray
#        Invoke-WebRequest -Uri $ollamaInstallerUrl -OutFile $ollamaTarget -UseBasicParsing
#    } catch {
#        Write-Host "  [AVISO] No se pudo descargar el instalador de Ollama (Timeout o error de red)." -ForegroundColor Yellow
#        Write-Host "          El portable se creará igual, pero deberás descargar OllamaSetup.exe manualmente" -ForegroundColor Yellow
#        Write-Host "          y colocarlo en: $portableBinDir" -ForegroundColor Yellow
#    }
# } else {
#    Write-Host "  - Instalador ya presente" -ForegroundColor Green
# }

Write-Host "  (Se omite descarga de instalador Ollama. Asegúrate de que la PC destino lo tenga instalado)" -ForegroundColor Gray

Write-Step "4) Eliminando cachés irrelevantes"
Get-ChildItem -Path $portableAppDir -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Write-Step "5) Creando scripts iniciar.bat e iniciar.ps1"
$batPath = Join-Path $portableRoot "iniciar.bat"
$ps1Path = Join-Path $portableRoot "iniciar.ps1"

$batContent = @'
@echo off
setlocal
cd /d "%~dp0sparky_app"
set "PORTABLE_ROOT=%cd%"
set "FFMPEG_BIN=%PORTABLE_ROOT%\bin\ffmpeg\bin"
set "PIPER_EXECUTABLE=%PORTABLE_ROOT%\tools\piper\piper.exe"
set "PATH=%FFMPEG_BIN%;%PATH%"
echo Iniciando Sparky portable...
.\bin\python-embed\python.exe sparky_launcher.py
if errorlevel 1 (
    echo Hubo un error iniciando Sparky. Revisa server_output.log.
)
pause
'@
Set-Content -Path $batPath -Value $batContent -Encoding ASCII

$ps1Content = @'
Set-StrictMode -Version Latest
Set-Location -Path (Join-Path $PSScriptRoot "sparky_app")
$env:FFMPEG_BIN = Join-Path (Get-Location) "bin\ffmpeg\bin"
$env:PIPER_EXECUTABLE = Join-Path (Get-Location) "tools\piper\piper.exe"
$env:PATH = "$env:FFMPEG_BIN;$env:PATH"
Write-Host "Iniciando Sparky portable..." -ForegroundColor Cyan
& .\bin\python-embed\python.exe sparky_launcher.py
'@
Set-Content -Path $ps1Path -Value $ps1Content -Encoding UTF8

Write-Step "Listo"
Write-Host "Copia lista en: $portableRoot" -ForegroundColor Green
Write-Host "Estructura:" -ForegroundColor White
Write-Host "  - sparky_app → proyecto completo con models/tools/venv" -ForegroundColor Gray
Write-Host "  - sparky_app\bin → Python embebido + FFmpeg + instalador Ollama" -ForegroundColor Gray
Write-Host "  - iniciar.bat / iniciar.ps1 → lanzadores para el pendrive" -ForegroundColor Gray
Write-Host ""
Write-Host "Para probar: ejecuta iniciar.bat dentro de DIST_PORTABLE y verifica http://127.0.0.1:7860/app" -ForegroundColor Yellow

