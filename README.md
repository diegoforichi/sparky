# Sparky - Asistente Educativo de Feria

Chatbot conversacional 100% offline impulsado por IA, diseñado para ferias educativas. Escucha por micrófono, responde con voz y mantiene conversaciones seguras con adolescentes.

## Características

- ✅ **100% Offline:** No requiere internet, toda la IA corre localmente
- ✅ **Seguro:** Filtros de contenido para menores de edad
- ✅ **Voz bidireccional:** Escucha y responde con voz
- ✅ **Multi-dispositivo:** Acceso desde tablets/PCs en red local
- ✅ **Personalizable:** Configura la personalidad del bot en tiempo real
- ✅ **Gratuito:** Sin costos de API, usa modelos open source

## Stack Tecnológico

- **LLM:** Ollama (modelo configurable desde `config.json`, por defecto `llama3.2:1b`)
- **ASR (Escucha):** Vosk (modelo español offline incluido en `models/vosk-es`)
- **TTS (Voz):** Piper + pydub (voz neural offline)
- **UI:** Gradio 5.x (interfaz web)
- **Audio:** FFmpeg (procesamiento y normalización de audio)

## Requisitos

- Windows 10/11 (64 bits)
- CPU con al menos 4 núcleos (6+ recomendado)
- 8 GB RAM mínimo (16 GB recomendado)
- 10 GB libres en disco (incluye modelos)
- Micrófono y parlantes

> El launcher automatiza la instalación de Python 3.11, FFmpeg y Ollama mediante `winget`. Si ya están presentes, solo se actualizan.

## Puesta en marcha con SparkyLauncher

1. **Copiar carpeta:** Lleva todo el contenido del proyecto (`botlive`) al PC destino (incluye `models`, `tools`, `config.json`, `SparkyLauncher.bat`, etc.).
2. **Ejecutar:** Doble clic en `SparkyLauncher.bat` (o `run_sparky.ps1` desde PowerShell con permisos de ejecución).
3. **El script hace todo automáticamente:**
   - Verifica `winget`.
   - Instala/actualiza Python 3.11.
   - Instala/actualiza FFmpeg.
   - Instala/actualiza Ollama y lo arranca (servicio o proceso).
   - Lee `config.json` para saber qué modelo descargar (`ollama pull`).
   - Crea/actualiza el entorno virtual en `venv/` y instala `requirements.txt`.
   - Inicia `feria_bot.py` en segundo plano y abre `http://127.0.0.1:7860/app`.
4. **Listo:** Usa la app desde el navegador. El log se guarda en `server_output.log`.

> Si `winget` no está instalado, el script lo indicará. Solo hay que instalar “App Installer” desde Microsoft Store y volver a ejecutar el launcher.

## Paquete portable (pendrive)

Cuando necesites una carpeta auto-contenida para llevar Sparky a otra PC sin reinstalar dependencias, ejecuta:

```powershell
.\crear_portable.ps1
```

El script realiza lo siguiente:

- Clona el proyecto completo (incluyendo `venv/`, `models/`, `tools/`) dentro de `DIST_PORTABLE\sparky_app`.
- Descarga una única vez (cachea en `.portable_cache/`):
  - Python embebido 3.11.9 (`bin\python-embed\`).
  - FFmpeg essentials (`bin\ffmpeg\`), usado por Vosk/pydub.
  - El instalador oficial `OllamaSetup.exe` (`bin\OllamaSetup.exe`) para tenerlo a mano si la PC destino aún no lo tiene.
- Genera los lanzadores `DIST_PORTABLE\iniciar.bat` e `iniciar.ps1` que preparan el `PATH` y arrancan `sparky_launcher.py` usando el `venv` ya empacado.

### Uso del paquete

1. Copia la carpeta `DIST_PORTABLE` (o su contenido) al pendrive/PC destino.
2. Ejecuta `iniciar.bat` (o `iniciar.ps1`) desde ahí. El bot usará la versión local de Python, FFmpeg y Piper sin tocar la instalación del sistema.
3. Si la máquina nueva no tiene Ollama, ejecuta `bin\OllamaSetup.exe` antes de iniciar para instalarlo y descargar el modelo configurado.

> Repite `crear_portable.ps1` cada vez que actualices el código: el script rehace la carpeta portable y reutiliza las descargas cacheadas.

## Modelos y assets incluidos

- Carpeta `models/vosk-es`: modelo de reconocimiento de voz en español (Vosk).
- Carpeta `models/piper`: voz español para Piper.
- Carpeta `tools/`: binarios auxiliares (Piper, utilidades de audio, etc.).

Asegúrate de copiar estas carpetas al nuevo PC; son parte esencial del modo offline.

## Uso

### Interfaces Disponibles

**Kiosco (Usuarios):**
- **URL Local:** http://localhost:7860/app
- **Desde tablet:** http://IP_DEL_PC:7860/app (ej: http://192.168.1.23:7860/app)
- **Qué muestra:** Chat + Onda visual + Botón de micrófono
- **Para quién:** Adolescentes/visitantes del stand

**Configuración (Admin):**
- **URL:** http://localhost:7860/admin
- **Qué muestra:** Panel de configuración (modelo + prompt)
- **Para quién:** Operador del stand

### Cómo Interactuar

1. Abre http://localhost:7860/app en tu navegador
2. **Mantén presionado** el botón del micrófono
3. **Habla** (ej: "Hola, me llamo Ana")
4. **Suelta** el botón
5. Sparky transcribe, piensa y responde con voz

### Configuración del Stand (Tablet + PC)

**Opción A: PC con parlante grande**
```
PC (Servidor) + Parlante Bluetooth
         │
      Wi-Fi Local
         │
    Tablet (Kiosco)
```
- El adolescente usa la tablet para hablar y ver el chat
- La voz de Sparky sale del parlante conectado al PC
- Todos en el stand escuchan

**Opción B: Tablet con audífonos**
- Conecta audífonos Bluetooth a la tablet
- Experiencia privada para cada usuario

### Encontrar tu IP para acceso desde tablets

```powershell
ipconfig
```

Busca "Dirección IPv4" (ej: 192.168.1.23). Luego abre en la tablet:
- Kiosco: `http://192.168.1.23:7860/app`
- Config: `http://192.168.1.23:7860/admin`

## Personalización

### Cambiar la Personalidad del Bot

1. Abre http://localhost:7860/admin
2. Edita el "System Prompt"
3. Pulsa "Guardar Configuración"
4. Los cambios se aplican inmediatamente

### Usar el Modelo "Sparky" Horneado (Opcional)

```bash
# Crear modelo personalizado con prompt fijo
ollama create sparky -f Modelfile

# Cambiar en Config (http://localhost:7860/admin):
# Modelo Ollama → "sparky"
```

## Solución de Problemas

### El micrófono graba pero no responde

**Causa:** Ollama no está corriendo o no tiene modelos.

**Solución:**
```bash
ollama list           # Ver modelos instalados
ollama pull llama3.2:3b  # Descargar si falta
ollama run llama3.2:3b "hola"  # Probar
```

### Error "ffprobe not found"

**Causa:** FFmpeg no está instalado.

**Solución:**
```bash
winget install -e --id Gyan.FFmpeg
# Reiniciar PowerShell después de instalar
```

### La voz no se escucha

**Posibles causas:**
- Piper no está instalado (`piper --version` debería responder desde PowerShell).
- Falta el archivo `es_ES-mls-medium.onnx` (u otra voz) en `models/piper/`.
- El volumen del PC o parlantes está silenciado.

**Solución:**
1. Repite el paso **3. Instalar Piper TTS**.
2. Reinicia PowerShell y vuelve a ejecutar `iniciar_sparky.ps1`.
3. Comprueba que el audio del PC esté activo.

### No se ve la onda visual

**Causa:** El componente HTML no se está actualizando.

**Solución:** Recarga la página con Ctrl+F5.

### Puerto 7860 ocupado

**Solución:**
```bash
# Detener procesos Python
Get-Process python | Stop-Process -Force

# Volver a ejecutar
python feria_bot.py
```

## Características Avanzadas

### Timeout de Inactividad

- Después de **2 minutos** sin interacción: Mensaje de alerta
- El script de timeout está integrado en la UI del kiosco

### Onda Visual

- **Gris:** Bot en reposo (idle)
- **Morado:** Procesando audio
- **Turquesa:** Hablando

### Límite de Historial

- El bot recuerda solo los últimos **8 turnos** de conversación
- Esto mantiene las respuestas rápidas y relevantes

## Arquitectura

```
┌──────────────────────────────┐
│   PC Servidor                │
│   - Ollama (LLM)            │
│   - Vosk (ASR)              │
│   - Piper + simpleaudio     │
│   - Gradio (Web Server)     │
│     * :7860/app → Kiosco    │
│     * :7860/admin → Config  │
└──────────┬───────────────────┘
           │
        Wi-Fi Local
           │
    ┌──────┴────────┬────────┐
    │               │        │
┌───▼───┐      ┌───▼───┐   │
│Tablet │      │Tablet │   │
│  1    │      │  2    │   │
└───────┘      └───────┘   │
```

## Licencia

Proyecto educativo de demostración. Libre de usar y modificar.

## Créditos

- **Ollama:** https://ollama.com
- **Vosk:** https://alphacephei.com/vosk/
- **Gradio:** https://gradio.app
- **Piper:** https://github.com/rhasspy/piper

---

**Versión:** 1.0  
**Autor:** Proyecto Educativo  
**Última actualización:** Octubre 2025
