Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Section($message, $color = "Cyan") {
    Write-Host ""
    Write-Host ("=" * 60) -ForegroundColor $color
    Write-Host "  $message" -ForegroundColor "Yellow"
    Write-Host ("=" * 60) -ForegroundColor $color
    Write-Host ""
}

function Has-Command($name) {
    return [bool](Get-Command $name -ErrorAction SilentlyContinue)
}

function Winget-InstallOrUpgrade($id) {
    try {
        winget install --id $id -e --accept-source-agreements --accept-package-agreements | Out-Null
    } catch {
        try {
            winget upgrade --id $id -e --accept-source-agreements --accept-package-agreements | Out-Null
        } catch {
            throw $_
        }
    }
}

function Ensure-WingetAvailable {
    if (-not (Has-Command "winget")) {
        Write-Host "winget no está disponible en este equipo. Instálalo desde Microsoft Store (App Installer) y vuelve a ejecutar el launcher." -ForegroundColor Red
        throw "winget no encontrado"
    }
}

function Ensure-Python {
    if (-not (Has-Command "python")) {
        Write-Host "[INFO] Instalando Python 3.11..." -ForegroundColor Cyan
        Winget-InstallOrUpgrade "Python.Python.3.11"
    }

    $versionOutput = & python --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[WARN] No se pudo obtener la versión de Python. Se intentará reinstalar." -ForegroundColor Yellow
        Winget-InstallOrUpgrade "Python.Python.3.11"
        $versionOutput = & python --version 2>&1
    }

    if ($versionOutput -match "Python (\d+)\.(\d+)") {
        $major = [int]$matches[1]
        $minor = [int]$matches[2]
        if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
            Write-Host "[INFO] Actualizando Python a la versión 3.11..." -ForegroundColor Cyan
            Winget-InstallOrUpgrade "Python.Python.3.11"
        }
    }
}

function Ensure-FFmpeg {
    if (Has-Command "ffmpeg") {
        return
    }

    Write-Host "[INFO] Instalando FFmpeg..." -ForegroundColor Cyan
    try {
        Winget-InstallOrUpgrade "FFmpeg.FFmpeg"
    } catch {
        Winget-InstallOrUpgrade "Gyan.FFmpeg"
    }
}

function Get-PythonPath {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) {
        return $cmd.Source
    }

    $candidates = @(
        (Join-Path $env:LocalAppData "Programs\Python\Python311\python.exe"),
        (Join-Path $env:LocalAppData "Programs\Python\Python312\python.exe"),
        "C:\Program Files\Python311\python.exe",
        "C:\Program Files\Python312\python.exe"
    )

    foreach ($candidate in $candidates) {
        if (Test-Path $candidate) {
            return $candidate
        }
    }

    throw "No se encontró python.exe después de la instalación."
}

function Ensure-Ollama {
    if (-not (Has-Command "ollama")) {
        Write-Host "[INFO] Instalando Ollama..." -ForegroundColor Cyan
        Winget-InstallOrUpgrade "Ollama.Ollama"
    } else {
        Write-Host "[INFO] Verificando actualizaciones de Ollama..." -ForegroundColor Cyan
        try {
            winget upgrade --id "Ollama.Ollama" -e --accept-source-agreements --accept-package-agreements | Out-Null
        } catch {
            Write-Host "[WARN] No se pudo actualizar Ollama vía winget. Se continuará con la versión instalada." -ForegroundColor Yellow
        }
    }

    try {
        $service = Get-Service -Name "Ollama" -ErrorAction SilentlyContinue
        if ($service) {
            if ($service.Status -ne "Running") {
                Start-Service "Ollama"
                Start-Sleep -Seconds 2
            }
        } elseif (-not (Get-Process -Name "ollama" -ErrorAction SilentlyContinue)) {
            Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
            Start-Sleep -Seconds 2
        }
    } catch {
        Write-Host "[WARN] No se pudo iniciar automáticamente el servicio de Ollama. Asegúrate de ejecutarlo manualmente si el bot no responde." -ForegroundColor Yellow
    }
}

function Ensure-VenvAndDeps([string]$projectRoot, [string]$pythonExe) {
    $venvPath = Join-Path $projectRoot "venv"
    $venvPython = Join-Path $venvPath "Scripts\python.exe"

    if (-not (Test-Path $venvPython)) {
        Write-Host "[INFO] Creando entorno virtual..." -ForegroundColor Cyan
        & $pythonExe -m venv $venvPath
    }

    $venvPython = Join-Path $venvPath "Scripts\python.exe"
    Write-Host "[INFO] Actualizando pip..." -ForegroundColor Cyan
    & $venvPython -m pip install --upgrade pip | Out-Null
    Write-Host "[INFO] Instalando dependencias..." -ForegroundColor Cyan
    & $venvPython -m pip install -r (Join-Path $projectRoot "requirements.txt")

    return $venvPython
}

function Ensure-OllamaModel([string]$modelName) {
    if (-not $modelName) {
        return
    }

    Write-Host "[INFO] Verificando modelo Ollama '$modelName'..." -ForegroundColor Cyan
    try {
        $models = (& ollama list) | ForEach-Object { ($_ -split '\s+')[0] }
        if ($models -contains $modelName) {
            return
        }
    } catch {
        Write-Host "[WARN] No se pudo listar modelos de Ollama. Se intentará descargar igualmente." -ForegroundColor Yellow
    }

    & ollama pull $modelName
}

function Get-ModelFromConfig([string]$configPath) {
    $default = "llama3.2:1b"
    if (-not (Test-Path $configPath)) {
        return $default
    }

    try {
        $json = Get-Content $configPath -Raw | ConvertFrom-Json
        if ($json.model) { return $json.model }
        if ($json.MODEL_OLLAMA) { return $json.MODEL_OLLAMA }
    } catch {
        Write-Host "[WARN] No se pudo leer config.json. Se usará el modelo predeterminado ($default)." -ForegroundColor Yellow
    }

    return $default
}

function Start-Sparky([string]$venvPython, [string]$projectRoot) {
    $logPath = Join-Path $projectRoot "server_output.log"
    if (Test-Path $logPath) {
        Clear-Content $logPath
    } else {
        New-Item -ItemType File -Path $logPath -Force | Out-Null
    }

    Write-Host "[INFO] Iniciando servidor Sparky..." -ForegroundColor Green
    $startInfo = @{
        FilePath               = $venvPython
        ArgumentList           = "feria_bot.py"
        WorkingDirectory       = $projectRoot
        WindowStyle            = "Hidden"
        RedirectStandardOutput = $logPath
        RedirectStandardError  = $logPath
    }

    Start-Process @startInfo | Out-Null

    Write-Host "[INFO] Esperando a que la interfaz esté lista..." -ForegroundColor Cyan
    $appReady = $false
    for ($i = 0; $i -lt 60; $i++) {
        try {
            $response = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:7860/app" -TimeoutSec 2
            if ($response.StatusCode -eq 200) {
                $appReady = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 1
        }
    }

    if ($appReady) {
        Write-Host "[OK] Sparky está listo en http://127.0.0.1:7860/app" -ForegroundColor Green
        Start-Process "http://127.0.0.1:7860/app"
    } else {
        Write-Host "[WARN] No se pudo verificar la carga de la interfaz. Revisa server_output.log si no responde." -ForegroundColor Yellow
    }
}

try {
    $projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
    Set-Location $projectRoot

    Write-Section "Sparky - Launcher Automático"

    Ensure-WingetAvailable
    Ensure-Python
    Ensure-FFmpeg
    Ensure-Ollama

    $pythonExe = Get-PythonPath
    $model = Get-ModelFromConfig (Join-Path $projectRoot "config.json")
    Ensure-OllamaModel $model

    $venvPython = Ensure-VenvAndDeps $projectRoot $pythonExe
    Start-Sparky $venvPython $projectRoot

    Write-Host ""
    Write-Host "Listo. Si cierras esta ventana, Sparky seguirá corriendo en segundo plano." -ForegroundColor Green
    Write-Host "Para detenerlo, cierra la ventana o detén el proceso python desde el Administrador de tareas." -ForegroundColor Gray
} catch {
    Write-Host ""
    Write-Host "⚠️  Ocurrió un error. Revisa el mensaje y corrige antes de reintentar." -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

