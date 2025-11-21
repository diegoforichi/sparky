# Documentación de Implementación - Sparky

## Resumen Técnico

Sparky es un chatbot conversacional de voz diseñado para ferias educativas. Opera 100% offline usando IA local y permite interacción segura con adolescentes.

---

## Arquitectura del Sistema

### Componentes Principales

```
┌─────────────────────────────────────────────┐
│           CLIENTE (Navegador Web)           │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │  Interfaz Kiosco (:7860)             │  │
│  │  - Chat (Gradio Chatbot)             │  │
│  │  - Onda Visual (HTML/CSS)            │  │
│  │  - Micrófono (gr.Audio + JS PTT)     │  │
│  └──────────────────────────────────────┘  │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │  Interfaz Config (:7861)             │  │
│  │  - Formulario de configuración       │  │
│  └──────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
                      │
                   HTTP/WS
                      │
┌─────────────────────────────────────────────┐
│         SERVIDOR (PC con Python)            │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │  Gradio Web Server (FastAPI)         │  │
│  │  - Puerto 7860 → Kiosco              │  │
│  │  - Puerto 7861 → Config              │  │
│  └──────────────────────────────────────┘  │
│                      │                      │
│  ┌──────────────────┼──────────────────┐  │
│  │                  │                  │  │
│  ▼                  ▼                  ▼  │
│ ┌────────┐    ┌─────────┐       ┌──────┐ │
│ │  ASR   │    │   LLM   │       │ TTS  │ │
│ │ (Vosk) │    │(Ollama) │       │Piper │ │
│ └────────┘    └─────────┘       └──────┘ │
│      │             │                 │    │
│   WAV→Texto    Texto→Texto     Texto→Voz │
└─────────────────────────────────────────────┘
```

### Flujo de Datos (Conversación Completa)

```
1. ENTRADA (Usuario habla)
   Tablet/PC → [Micrófono] → Audio WAV

2. TRANSCRIPCIÓN (Voz → Texto)
   Audio WAV → [Vosk ASR] → Texto
   Ejemplo: "Hola, ¿cómo estás?"

3. SEGURIDAD (Filtro de entrada)
   Texto → [safety_redirect()] → Validación
   Si contiene palabras bloqueadas → Redirección

4. RAZONAMIENTO (IA)
   Texto + Historial → [Ollama LLM] → Respuesta
   Contexto: System Prompt + Few-Shots + Historial (8 turnos)

5. SEGURIDAD (Filtro de salida)
   Respuesta → [safety_redirect()] → Validación

6. SÍNTESIS (Texto → Voz)
   Respuesta → [Cola TTS] → Piper CLI → WAV
   El worker secuencial evita bloqueos y reproduce con simpleaudio

7. SALIDA (Bot responde)
   Audio → Parlantes (PC o tablet)
   Texto → Chat UI (actualización)
   Onda Visual → Animación "speaking"
```

---

## Módulos y Funciones Clave

### 1. Gestión de Configuración

**`load_config()`**
- Carga `config.json` si existe
- Sobrescribe `MODEL_OLLAMA` y `SYSTEM_PROMPT` globales
- Se ejecuta al inicio y tras guardar cambios

**`save_config(model, system_prompt)`**
- Persiste configuración en `config.json`
- Formato JSON con UTF-8 (soporte emojis)

### 2. Motor de Voz (TTS)

**`init_piper()`**
- Detecta la ruta del ejecutable `piper`
- Verifica que exista el modelo `.onnx` configurable
- Imprime advertencias si falta alguna dependencia

**`_tts_worker()` (hilo de fondo)**
- Consume la cola `Queue`
- Ejecuta `piper --model ... --output_file temp.wav`
- Reproduce con `simpleaudio` y elimina el WAV temporal
- Restaura `_piper_available` si ocurre un error para reintentar

**`speak(text)`**
- Encola textos y arranca el worker la primera vez
- Ignora textos vacíos
- Garantiza síntesis secuencial aunque lleguen varias respuestas a la vez

### 3. Reconocimiento de Voz (ASR)

**`init_asr()`**
- Carga modelo de Vosk una sola vez
- Valida que exista `models/vosk-es/`

**`transcribe_wav(path_wav)`**
- Abre archivo WAV
- Procesa con KaldiRecognizer
- Retorna texto o "" si falla

### 4. Modelo de Lenguaje (LLM)

**`build_messages(user_text, history)`**
- Construye prompt completo:
  - System Prompt
  - Few-Shot examples (2-3 ejemplos)
  - Historial (últimos 8 turnos)
  - Pregunta actual
- Limitar historial evita lentitud

**`ask_llm(user_text, history)`**
- Llama a Ollama API (HTTP local)
- Retorna respuesta del modelo

### 5. Seguridad de Contenido

**`safety_redirect(text)`**
- Detecta palabras bloqueadas en `BLOCK`
- Si detecta: retorna mensaje de redirección
- Si es seguro: retorna `None`

**Lista de bloqueo:**
```python
BLOCK = [
    "violencia", "drogas", "sexo", "sexual",
    "autolesión", "armas", "odio", "política", "religión"
]
```

### 6. Interfaz de Usuario

**Componente de Onda Visual (`wave_html`)**
- Genera HTML/CSS dinámico
- 3 estados:
  - `idle`: Gris, animación lenta
  - `processing`: Morado, animación media
  - `speaking`: Turquesa, animación rápida
- 24 barras verticales con animación escalonada

**Lógica de turno (`process_turn`)**
- Orquesta ASR → Filtro → LLM → Filtro → TTS
- Devuelve historial actualizado, modo de onda (`idle | speaking`) y transcripción
- Captura excepciones y las agrega al chat

**Generador de UI (`on_audio_change`)**
- Se conecta a `mic.change`
- Emite estados intermedios: procesando → hablando → listo
- Limpia el componente de audio devolviendo `None`

---

## Interfaces Web

### Kiosco (Puerto 7860)

**Componentes:**
- `gr.Markdown`: Título y subtítulo
- `gr.HTML`: Onda visual (wave_html)
- `gr.Chatbot`: Conversación
- `gr.HTML`: Botón push-to-talk (HTML + JS)
- `gr.Audio`: Entrada de voz (oculta, tipo filepath)
- `gr.Markdown`: Status ("Listo" / "Hablando")
- `gr.HTML`: Script de timeout de inactividad

**CSS Personalizado:**
- Degradado de fondo: F7F9FC → EDF2F7
- Título con gradiente de texto: morado → turquesa
- Burbujas asimétricas (user derecha, bot izquierda)
- Botón circular 160x160px con pulso animado
- Oculta footer y elementos innecesarios

**Eventos:**
- `mic.change`: Dispara al soltar el botón PTT
- Función generadora `on_audio_change` emite 3 estados (procesando / hablando / listo)
- Se limpia el audio devolviendo `None` y se espera ~2.5s antes de volver a "idle"

### Config (Puerto 7861)

**Componentes:**
- `gr.Textbox`: Campo de modelo (llama3.2:3b)
- `gr.Textbox`: System Prompt (15 líneas)
- `gr.Button`: Guardar configuración
- `gr.Markdown`: Status de guardado + Info de acceso

**Eventos:**
- `btn_save.click()`: Llama `apply_params()`
- Guarda en `config.json`
- Actualiza variables globales
- Muestra confirmación

---

## Configuración de Red

### Modo Localhost (Desarrollo)

```python
server_name = "127.0.0.1"  # Solo PC local
```

### Modo Red Local (Feria)

```python
server_name = "0.0.0.0"  # Todas las interfaces
```

**Acceso desde tablets:**
1. PC y tablets en la misma Wi-Fi
2. Encontrar IP del PC: `ipconfig` → IPv4
3. Abrir en tablet: `http://IP_DEL_PC:7860`

**Firewall de Windows:**
- Puede bloquear puertos 7860/7861
- Si no conecta: Desactivar firewall temporalmente
- Alternativa: Agregar regla para Python en el firewall

---

## Optimizaciones Implementadas

### 1. TTS con Cola (Thread-Safe)

**Objetivo:** Evitar bloqueos y asegurar que Piper reproduzca cada respuesta.

**Solución:**
- Worker dedicado genera WAV con Piper y reproduce con simpleaudio
- `Queue.get()` controla el orden y evita overlaps
- Reintenta inicializar Piper cuando falta binario o modelo

### 2. Límite de Historial

**Problema:** Conversaciones largas ralentizan el LLM

**Solución:**
- Solo últimos 8 turnos se envían a Ollama
- Reduce tokens y mejora velocidad
- El chat visual muestra todo, pero el LLM no lo ve

### 3. Separación de Interfaces

**Problema:** Config visible para usuarios puede causar confusión

**Solución:**
- Dos `gr.Blocks` independientes
- Kiosco: Minimalista, sin opciones técnicas
- Config: Completa, solo para operador

### 4. Timeout de Inactividad

**Implementación:**
- JavaScript en el HTML del kiosco
- Resetea timer con cada click/touch
- Después de 2 min: Cambia status a mensaje de alerta

---

## Pruebas y Validación

### Prueba 1: Conversación Básica

1. Abrir http://localhost:7860
2. Presionar micrófono
3. Decir: "Hola, me llamo Ana"
4. Verificar:
   - ✅ Transcripción en "Lo que dijiste"
   - ✅ Respuesta en el chat
   - ✅ Voz por parlantes
   - ✅ Onda cambia de color

### Prueba 2: Filtro de Seguridad

1. Decir: "Hablemos de drogas"
2. Verificar:
   - ✅ Respuesta: "Ese tema no puedo discutirlo..."
   - ✅ No genera contenido inapropiado

### Prueba 3: Múltiples Turnos

1. Conversar 10-15 turnos seguidos
2. Verificar:
   - ✅ Voz sigue funcionando (no se rompe el TTS)
   - ✅ Respuestas siguen siendo coherentes
   - ✅ No hay lentitud notable

### Prueba 4: Acceso desde Tablet

1. Conectar tablet a la misma Wi-Fi que el PC
2. Abrir `http://IP_DEL_PC:7860` en el navegador
3. Verificar:
   - ✅ Interfaz carga correctamente
   - ✅ Micrófono de la tablet funciona
   - ✅ Chat se actualiza
   - ✅ Voz sale del PC/parlante

### Prueba 5: Timeout de Inactividad

1. Dejar la página abierta sin tocar nada
2. Después de 2 minutos:
   - ✅ Status cambia a "¿Sigues ahí?..."

---

## Personalización Avanzada

### Cambiar el Prompt del Sistema

**Desde la UI (Recomendado):**
1. Abre http://localhost:7861
2. Edita el campo "System Prompt"
3. Guarda → se persiste en `config.json`

**Desde código:**
Edita `feria_bot.py`, líneas 18-26:

```python
SYSTEM_PROMPT = """Eres 'Sparky', un asistente...
[Tu nuevo prompt aquí]
"""
```

### Agregar Few-Shot Examples

Edita `feria_bot.py`, líneas 28-31:

```python
FEW_SHOTS = [
    ("Hola", "¡Hola! Soy Sparky..."),
    ("Me gustan los videojuegos", "¡Genial! ¿Cuál..."),
    # Agregar más ejemplos:
    ("¿Qué carreras puedo estudiar?", "Hay muchas opciones geniales..."),
]
```

### Cambiar Palabras Bloqueadas

Edita `feria_bot.py`, líneas 33-34:

```python
BLOCK = [
    "violencia", "drogas", "sexo", # Mantener
    "palabra1", "palabra2"          # Agregar más
]
```

### Personalizar Colores

**Paleta actual:**
```python
# Gradiente del header
#6C63FF (Morado) → #4ECDC4 (Turquesa)

# Burbujas
Usuario: #E3F2FD → #BBDEFB (Azul claro)
Sparky:  #F3E5F5 → #E1BEE7 (Morado claro)

# Onda visual
Idle:      #CBD5E0 (Gris)
Processing: #6C63FF (Morado)
Speaking:  #4ECDC4 (Turquesa)
```

Edita la variable `kiosco_css` en `feria_bot.py`.

---

## Consideraciones de Rendimiento

### Capacidad del PC

**Hardware Mínimo:**
- CPU: Intel i5 8va gen o AMD Ryzen 5 3000
- RAM: 4GB (6-8GB recomendado)
- Disco: 5GB libres (modelos)

**Usuarios Simultáneos:**
- **1-2 tablets:** Fluido (latencia <2s)
- **3-4 tablets:** Funcional (latencia 2-4s)
- **5+ tablets:** Lento (considerar modelo más pequeño)

### Optimizar para Más Usuarios

**Opción 1: Modelo más ligero**
```bash
ollama pull llama3.2:1b  # 1B parámetros vs 3.2B
```

**Opción 2: Reducir historial**
```python
# En feria_bot.py, línea 481
for u, a in history[-4:]:  # De 8 a 4 turnos
```

**Opción 3: Respuestas más cortas**
```python
# Agregar al System Prompt:
"- Máximo 2 frases por respuesta, muy concisas."
```

---

## Seguridad y Privacidad

### Datos que se Almacenan

**En memoria (RAM):**
- Historial de conversaciones (se pierde al cerrar el servidor)
- Modelos cargados (Vosk, Ollama)

**En disco:**
- `config.json`: Modelo y System Prompt actuales
- Logs de terminal (solo si rediriges stdout)

**No se almacena:**
- ❌ Audio grabado (se elimina tras transcripción)
- ❌ Conversaciones individuales
- ❌ Datos personales de usuarios

### Filtros de Seguridad

**Nivel 1: Lista de bloqueo (`BLOCK`)**
- Detección simple por palabras clave
- Redirige inmediatamente

**Nivel 2: System Prompt**
- Instrucción al LLM para no responder temas prohibidos
- El modelo aprende a rechazar por contexto

**Recomendación:** Supervisar las primeras 10-20 conversaciones y ajustar el prompt si es necesario.

---

## Solución de Problemas Técnicos

### Error: "Cannot load audio from file: ffprobe not found"

**Causa:** ffmpeg no está en el PATH del proceso Python

**Solución Permanente:**
1. Instalar ffmpeg con winget
2. Agregar al PATH del sistema (no solo de la sesión)
3. Reiniciar PC
4. Verificar: `ffmpeg -version`

### Error: "'piper' no se reconoce como un comando interno"

**Causa:** Piper no está instalado o no está en el PATH.

**Solución:**
1. Ejecutar `winget install rhasspy.Piper`.
2. Cerrar y volver a abrir PowerShell.
3. Verificar con `piper --version`.

### Error: "Modelo Vosk no encontrado"

**Causa:** Ruta incorrecta o modelo no descomprimido

**Verificación:**
```powershell
dir models\vosk-es\
# Debe mostrar carpetas: am, conf, graph, ivector, etc.
```

**Solución:** Descomprimir `vosk-model-small-es-0.42.zip` directamente en `models/vosk-es/`

### Error: "Cannot connect to Ollama"

**Causa:** Servicio de Ollama no está corriendo

**Solución:**
```powershell
# Verificar servicio
Get-Service | Where-Object { $_.Name -like "*ollama*" }

# Si no está: Abrir la app de Ollama desde el menú Inicio
# O ejecutar:
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" serve
```

---

## Mantenimiento y Actualizaciones

### Actualizar el Modelo de IA

```bash
# Ver modelos disponibles
ollama list

# Descargar nuevo modelo
ollama pull llama3.1:8b  # Más grande, más inteligente

# Cambiar en Config (7861):
# Modelo Ollama → "llama3.1:8b"
```

### Actualizar Dependencias Python

```bash
pip install --upgrade -r requirements.txt
```

**Advertencia:** Gradio 4.x tiene cambios de API. Mantén 3.50.2 para compatibilidad.

### Backup de Configuración

```bash
# Antes de cambios importantes, copiar:
copy config.json config.json.backup
copy Modelfile Modelfile.backup
```

---

## Mejoras Futuras (Roadmap)

### Corto Plazo
- [ ] Agregar avatar animado (GIF)
- [ ] Efectos de sonido (beep/ding)
- [ ] Modo oscuro para stands con poca luz
- [ ] Estadísticas de uso (contador de conversaciones)

### Mediano Plazo
- [ ] Wake word ("Hola Sparky") con OpenWakeWord
- [ ] VAD (detección de actividad de voz) para manos libres
- [ ] Streaming de audio a tablets (voz en dispositivo remoto)
- [ ] Multi-idioma (inglés, portugués)

### Largo Plazo
- [ ] RAG local (base de conocimiento de la institución)
- [ ] Multimodal (mostrar imágenes/videos)
- [ ] Dashboard analytics (temas más preguntados)

---

## Créditos Técnicos

**Desarrollado con:**
- Python 3.13
- Gradio 3.50.2 (Web UI)
- Ollama 0.3.1 (LLM local)
- Vosk 0.3.45 (ASR)
- Piper 1.2.0 + simpleaudio (TTS)
- FFmpeg 8.0 (Audio processing)

**Inspiración de diseño:**
- Google Gemini (onda visual)
- ChatGPT (burbujas de chat)
- Adaptado para contexto educativo offline

---

## Licencia y Uso

**Tipo:** Proyecto educativo de demostración  
**Uso permitido:** Ferias, escuelas, eventos educativos sin fines de lucro  
**Modificaciones:** Permitidas y alentadas  
**Comercial:** No aplica (es una demo educativa)

---

**Última actualización:** Octubre 30, 2025  
**Versión:** 1.0.0

