# Script de inicio para Sparky - Asistente de Feria
# Uso: .\iniciar_sparky.ps1 (desde PowerShell)

Write-Host ""
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host "  Sparky - Asistente de Feria" -ForegroundColor Yellow
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host ""

# Cambiar al directorio del script
Set-Location -Path $PSScriptRoot

# Liberar puertos utilizados anteriormente
$ports = @(7860, 7861)
foreach ($port in $ports) {
    Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty OwningProcess -Unique |
        ForEach-Object {
            try {
                Stop-Process -Id $_ -Force -ErrorAction Stop
                Write-Host "[OK] Puerto $port liberado (proceso $_ detenido)" -ForegroundColor DarkGray
            } catch {
                Write-Host "[WARN] No se pudo liberar el puerto $port (proceso $_)." -ForegroundColor Yellow
            }
        }
}

# Buscar ffmpeg
$ffmpegPath = "C:\Users\diego\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0-full_build\bin"
if (Test-Path $ffmpegPath) {
    $env:Path = "$ffmpegPath;" + $env:Path
    Write-Host "[OK] FFmpeg agregado al PATH" -ForegroundColor Green
} else {
    Write-Host "[WARN] FFmpeg no encontrado en la ruta esperada" -ForegroundColor Yellow
    Write-Host "       El audio podria no funcionar correctamente" -ForegroundColor Yellow
}

# Verificar Ollama
Write-Host ""
Write-Host "Verificando Ollama..." -ForegroundColor Cyan
try {
    & "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" list > $null 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Ollama funcionando" -ForegroundColor Green
    }
} catch {
    Write-Host "[ERROR] Ollama no encontrado" -ForegroundColor Red
    Write-Host "        Instala desde https://ollama.com" -ForegroundColor Red
    pause
    exit 1
}

# Verificar modelo de Vosk
Write-Host ""
Write-Host "Verificando modelo Vosk..." -ForegroundColor Cyan
if (Test-Path "models\vosk-es\am") {
    Write-Host "[OK] Modelo Vosk encontrado" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Modelo Vosk no encontrado en models\vosk-es\" -ForegroundColor Red
    Write-Host "        Descarga desde: https://alphacephei.com/vosk/models" -ForegroundColor Red
    pause
    exit 1
}

# Verificar Piper
Write-Host ""
Write-Host "Verificando Piper TTS..." -ForegroundColor Cyan
$piper = Get-Command piper -ErrorAction SilentlyContinue
if (-not $piper) {
    Write-Host "[WARN] Piper no encontrado en PATH" -ForegroundColor Yellow
    Write-Host "       Instala con: winget install rhasspy.Piper" -ForegroundColor Yellow
} elseif (-not (Test-Path "models\piper\es_ES-mls-medium.onnx")) {
    Write-Host "[WARN] Modelo Piper no encontrado en models\piper\" -ForegroundColor Yellow
    Write-Host "       Descarga desde https://github.com/rhasspy/piper/releases" -ForegroundColor Yellow
} else {
    Write-Host "[OK] Piper listo" -ForegroundColor Green
}

# Obtener IP local
Write-Host ""
Write-Host "Obteniendo IP local..." -ForegroundColor Cyan
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -like "192.168.*" -or $_.IPAddress -like "10.*" } | Select-Object -First 1).IPAddress
if ($ip) {
    Write-Host "[OK] IP local: $ip" -ForegroundColor Green
} else {
    $ip = "TU_IP"
    Write-Host "[WARN] No se pudo detectar IP automaticamente" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host "  URLs de Acceso" -ForegroundColor Yellow
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "KIOSCO (usuarios/tablets):" -ForegroundColor White
Write-Host "  - Local:  http://localhost:7860/app" -ForegroundColor Green
Write-Host "  - Red:    http://$ip:7860/app" -ForegroundColor Green
Write-Host ""
Write-Host "CONFIG (admin/PC):" -ForegroundColor White
Write-Host "  - Local:  http://localhost:7860/admin" -ForegroundColor Green
Write-Host ""
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Iniciando servidor..." -ForegroundColor Cyan
Write-Host "(Presiona Ctrl+C para detener)" -ForegroundColor Gray
Write-Host ""

# Activar entorno virtual y ejecutar
& .\venv\Scripts\python.exe feria_bot.py

