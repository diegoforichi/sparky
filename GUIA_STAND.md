# Guía Rápida para el Stand - Sparky

## Preparación Antes de la Feria

### 1. Verificar Instalación

```powershell
# Verificar Ollama
ollama list
# Debe mostrar: llama3.2:3b

# Verificar modelo Vosk
dir models\vosk-es\am
# Debe mostrar archivos del modelo

# Verificar ffmpeg
ffmpeg -version
# Debe mostrar: ffmpeg version 8.0
```

### 2. Arranque Rápido

**Opción A: Doble clic en `iniciar_sparky.bat`**

**Opción B: Desde PowerShell:**
```powershell
cd D:\desaLocal\botlive
.\venv\Scripts\activate
python feria_bot.py
```

### 3. Verificar que Arrancó

Verás este mensaje en la consola:
```
==================================================
Sparky - Asistente de Feria
==================================================
Kiosco (usuarios):    http://localhost:7860
Config (admin):       http://localhost:7861
==================================================
```

---

## Configuración del Stand

### Hardware Necesario

- **PC (Servidor):**
  - Debe estar conectado a Wi-Fi o crear punto de acceso
  - Parlante Bluetooth conectado (recomendado)
  - Pantalla para monitor/config opcional

- **Tablet(s):**
  - Conectada a la misma red Wi-Fi que el PC
  - Con micrófono funcional
  - Navegador actualizado (Chrome/Safari/Edge)

### Conectar Tablets

1. **En el PC:** Ejecuta `ipconfig` en PowerShell
2. **Anota la IPv4:** (ej: `192.168.1.23`)
3. **En la tablet:** Abre el navegador y ve a:
   - **Kiosco:** `http://192.168.1.23:7860`
4. **Prueba:** Presiona el botón del micrófono y habla

---

## Operación Durante la Feria

### Interfaz Kiosco (Tablets - Puerto 7860)

**Lo que ve el adolescente:**
- Título: "Sparky — Asistente Educativo (100% Offline y Gratuito)"
- Onda visual que late (indica si está escuchando/hablando)
- Chat con burbujas (usuario azul, Sparky morado)
- Botón circular gigante: "🎤 MANTÉN PRESIONADO PARA HABLAR"
- Status: "🟢 Listo para escuchar"

**Instrucciones para usuarios:**
1. Mantén presionado el botón del micrófono
2. Habla (ej: "Hola, ¿cómo estás?")
3. Suelta el botón
4. Espera respuesta (texto + voz)

### Interfaz Config (PC - Puerto 7861)

**Lo que ves tú (operador):**
- Campo "Modelo Ollama": `llama3.2:3b` o `sparky`
- Campo "System Prompt": Personalidad del bot
- Botón "Guardar Configuración"
- Información de acceso para tablets

**Cuándo usarla:**
- Ajustar el tono del bot (más formal/informal)
- Cambiar temas de conversación
- Probar con diferentes modelos

---

## Resolución Rápida de Problemas

### ❌ El bot no responde con voz

**Solución:**
1. Verifica que Ollama esté corriendo:
   ```powershell
   ollama list
   ```
2. Si no aparece el modelo, descárgalo:
   ```powershell
   ollama pull llama3.2:3b
   ```

### ❌ El micrófono no graba

**Solución:**
1. Verifica permisos de micrófono en el navegador
2. En Chrome: Ícono de candado → Configuración del sitio → Micrófono → Permitir

### ❌ Error "ffprobe not found"

**Solución:**
1. Reinicia la consola de PowerShell
2. Vuelve a ejecutar `python feria_bot.py`
3. Si persiste, reinstala ffmpeg:
   ```powershell
   winget install -e --id Gyan.FFmpeg
   ```

### ❌ La tablet no se conecta

**Solución:**
1. Verifica que PC y tablet estén en la misma red Wi-Fi
2. Desactiva temporalmente el firewall de Windows:
   - Panel de Control → Firewall → Desactivar
3. Prueba con `http://IP:7860` (no uses https)

### ❌ El bot está lento

**Solución:**
1. Limita el historial (ya configurado a 8 turnos)
2. Usa un modelo más pequeño:
   ```powershell
   ollama pull llama3.2:1b
   ```
   Luego cambia en Config (7861): Modelo → `llama3.2:1b`

---

## Tips para una Demo Exitosa

### Antes de Abrir el Stand

- [ ] Probar el bot con 5-10 conversaciones de prueba
- [ ] Verificar volumen de parlantes (audible pero no molesto)
- [ ] Limpiar conversaciones de prueba
- [ ] Dejar la tablet en pantalla completa (F11 en el navegador)
- [ ] Cargar completamente la batería de tablets

### Durante la Feria

- **Monitorea el PC** cada 30-60 minutos:
  - Verifica que ambos servidores sigan corriendo
  - Si el bot se comporta raro, reinicia con `iniciar_sparky.bat`

- **Reinicia conversaciones largas:**
  - Si un usuario lleva más de 10 turnos, recarga la página de la tablet
  - Esto libera memoria y mejora la fluidez

- **Ajusta el prompt según feedback:**
  - Si los adolescentes preguntan mucho sobre carreras → añade info al prompt
  - Si las respuestas son muy largas → pide "máximo 2 frases" en el prompt

### Después de la Feria

- Cierra los servidores con `Ctrl+C` en la consola
- Opcional: Revisar logs de errores en la consola

---

## Personalización Avanzada (Opcional)

### Cambiar Colores de la Interfaz

Edita en `feria_bot.py`, sección `kiosco_css`:

```python
# Degradado del header (actual: morado/turquesa)
background: linear-gradient(135deg, #6C63FF, #4ECDC4);

# Burbujas del usuario (actual: azul claro)
background: linear-gradient(135deg, #E3F2FD, #BBDEFB);

# Burbujas de Sparky (actual: morado claro)
background: linear-gradient(135deg, #F3E5F5, #E1BEE7);
```

### Ajustar Tamaño del Botón de Micrófono

Edita en `feria_bot.py`, sección `kiosco_css`:

```python
# Tamaño actual: 160x160px
width: 160px !important;
height: 160px !important;

# Para tablets grandes (10"+):
width: 200px !important;
height: 200px !important;
```

### Agregar Logo/Imagen del Stand

```python
# En demo_kiosco, después del título:
gr.Image("ruta/a/logo.png", height=80, show_label=False)
```

---

## Contacto y Soporte

Para dudas técnicas durante la feria, consulta este documento o revisa `README.md`.

¡Éxito en la feria educativa! 🎓

