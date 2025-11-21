# Consejos para Maximizar el Impacto en la Feria

## 🎯 Presentación del Stand

### Visual Llamativo

**Cartel/Banner:**
```
┌─────────────────────────────────┐
│                                 │
│    🤖 ¡HABLA CON SPARKY!       │
│                                 │
│  Asistente Inteligente 100%    │
│      Offline y Gratuito         │
│                                 │
│   👇 Toca la pantalla y        │
│      comienza a hablar          │
│                                 │
└─────────────────────────────────┘
```

**Puntos a destacar en tu cartel:**
- "100% OFFLINE - Sin internet"
- "Tecnología Gratuita y Accesible"
- "Habla y escucha respuestas en voz"
- "Seguro para menores"

### Setup Físico

**Opción A: Stand con Tablet** 
```
[Cartel]
    │
[Tablet en soporte]
    │
[Parlante Bluetooth] ← Volumen medio-alto
```

**Opción B: Stand con Monitor Táctil**
```
[Cartel]
    │
[Monitor Táctil 15-22"]
    │
[PC debajo de la mesa]
    │
[Parlante Bluetooth]
```

---

## 💬 Script de Presentación para Visitantes

### Versión Corta (10 segundos)
*"¡Hola! Aquí puedes hablar con Sparky, un asistente con inteligencia artificial que funciona sin internet. Toca el botón del micrófono, di algo y escucha su respuesta."*

### Versión Media (30 segundos)
*"Te presento a Sparky, un chatbot educativo con inteligencia artificial. Lo especial es que funciona 100% offline, sin necesidad de internet, usando tecnología gratuita. Mantén presionado el botón del micrófono, háblale sobre tus hobbies, música o lo que te guste, y él te responderá con voz. Es completamente seguro para adolescentes."*

### Versión Larga (1 minuto)
*"Este es Sparky, un proyecto educativo que demuestra cómo funciona la inteligencia artificial conversacional. A diferencia de ChatGPT o Google, que necesitan internet y pagan por API, Sparky corre 100% en esta computadora de forma gratuita.*

*Usa tres tecnologías principales:*
*1. Vosk para escuchar y entender tu voz*
*2. Llama, un modelo de lenguaje local, para generar respuestas*
*3. Un motor de síntesis de voz para hablar*

*Todo esto ocurre en tiempo real, sin enviar datos a ningún servidor externo. Está diseñado para ser seguro para menores, con filtros de contenido. Puedes probar hablándole sobre tus intereses, música, deportes, videojuegos... ¡Inténtalo!"*

---

## 🎤 Preguntas Frecuentes de Visitantes

### P: "¿Está conectado a internet?"
**R:** "No, funciona 100% offline. Todo el 'cerebro' está en este PC. Es como tener ChatGPT pero local y gratis."

### P: "¿Graba lo que digo?"
**R:** "Solo para transcribirlo al instante. No se guarda nada, ni audio ni texto. Cuando terminas la conversación, todo se borra."

### P: "¿Cuánto cuesta usar esto?"
**R:** "Cero. Todo el software es gratuito y open source: Ollama, Vosk, Python. Es un proyecto educativo para demostrar que la IA puede ser accesible."

### P: "¿Por qué a veces se equivoca o dice cosas raras?"
**R:** "Es un modelo de IA entrenado con información general, no es perfecto. Lo importante es que demuestra cómo funciona la tecnología de forma local. En producción, se entrenaría con datos específicos."

### P: "¿Puedo usarlo en mi colegio?"
**R:** "¡Sí! Todo el código es libre. Necesitas una PC decente, descargar los modelos gratuitos y seguir las instrucciones del README. No tiene costos recurrentes."

---

## 🎨 Ideas para Hacer el Stand Más Llamativo

### 1. Decoración Temática

- **Luces LED** alrededor de la pantalla (colores morado/turquesa)
- **Póster con el "rostro" de Sparky** (robot amigable o mascota)
- **Stickers/volantes** con QR al repositorio del proyecto

### 2. Interacción Guiada

**Primera vez (usuario nuevo):**
- Ten un "script de bienvenida" cerca:
  - "Hola Sparky, ¿cómo estás?"
  - "Me llamo [nombre]"
  - "Me gustan los videojuegos"
  - "¿Qué carreras puedo estudiar?"

**Desafío viral:**
- "Intenta hacer que Sparky hable de política" (fail → demuestra filtros de seguridad)
- "Pregúntale algo super específico de tu hobby"

### 3. Gamificación

**Tabla de "Conversaciones Más Largas":**
- Lleva un contador manual
- "Récord del día: 15 turnos de conversación"
- Incentiva a los visitantes a batir el récord

**Trivias:**
- "¿Sabías que Sparky funciona sin internet?"
- "¿Cuántos modelos de IA conoces que sean gratuitos?"

---

## 📸 Capturas/Video para Redes Sociales

### Contenido para Instagram/TikTok

**Video 1: "Conoce a Sparky" (15-30 seg)**
- Mostrar tablet
- Alguien habla: "Hola Sparky, ¿qué música te gusta?"
- Sparky responde con voz
- Caption: "IA conversacional 100% offline y gratuita en nuestro stand 🤖"

**Video 2: "Detrás de escenas" (30-60 seg)**
- Mostrar el PC con la terminal
- Explicar brevemente: "Aquí corre Ollama, un modelo de IA local"
- Mostrar la pantalla de config
- Caption: "Tecnología educativa accesible #IA #Educación"

**Foto 1: Setup completo**
- Stand con cartel, tablet y parlante
- Visitante interactuando
- Caption: "Nuestro asistente virtual Sparky está conversando con estudiantes"

---

## 🏆 Métricas de Éxito

### Durante la Feria, Lleva Registro de:

1. **Cantidad de interacciones** (contador manual o post-it)
2. **Preguntas más comunes** (anota las primeras 20-30)
3. **Tiempo promedio de conversación** (cronómetro)
4. **Feedback verbal:**
   - "¡Qué cool!"
   - "¿De verdad no necesita internet?"
   - "¿Puedo instalar esto en mi casa?"

### Después de la Feria

**Mejoras basadas en feedback:**
- Si muchos preguntan sobre carreras → ajustar prompt a orientación vocacional
- Si las respuestas son muy largas → reducir a "máximo 2 frases"
- Si hay lag → cambiar a modelo más pequeño (1b)

---

## 🔧 Ajustes Rápidos en Vivo

### Si las Respuestas son Demasiado Largas

1. Abre http://localhost:7861
2. Edita el System Prompt, agrega al final:
   ```
   IMPORTANTE: Máximo 2 frases por respuesta. Sé ultra conciso.
   ```
3. Guarda y listo

### Si el Bot es Muy Formal

Cambia en el prompt:
```
Antes: "Tono positivo y curioso"
Después: "Tono casual y amigable, como un compañero de clase"
```

### Si Quieres Enfocarlo en un Tema

Ejemplo: Solo carreras STEM

```python
# En Config (7861), reemplaza el prompt por:
Eres 'Sparky', un promotor de carreras STEM (ciencia, tecnología, ingeniería, matemáticas).
Tu misión: inspirar a adolescentes a considerar carreras técnicas.

Carreras que promueves:
- Ingeniería (software, mecánica, civil, biomédica)
- Ciencias (física, química, biología)
- Matemáticas aplicadas y estadística
- Tecnología (ciberseguridad, datos, IA, redes)

Reglas:
- Respuestas máximo 2 frases
- Relaciona sus hobbies con carreras STEM
- Tono inspirador y moderno
- No hables de temas inapropiados
```

---

## 💡 Ideas de Evolución Post-Feria

### Si Fue un Éxito, Puedes Agregar:

1. **Dashboard de estadísticas** (puerto 7862):
   - Contador de conversaciones
   - Temas más preguntados
   - Gráficos en tiempo real

2. **Modo Multi-Idioma:**
   - Detectar idioma del usuario
   - Responder en inglés/español/portugués

3. **Base de Conocimiento Local (RAG):**
   - Alimentar con PDFs/docs de tu institución
   - Sparky puede responder sobre carreras, becas, requisitos

4. **Avatar 3D:**
   - Integrar con Ready Player Me o similar
   - Rostro que se mueve al hablar

5. **Versión Móvil Nativa:**
   - App Android/iOS que se conecta al servidor
   - Mejor UX que navegador web

---

## 🎁 Bonus: Prompt "Presentador de Sparky"

Si quieres que Sparky se presente a sí mismo y explique el proyecto:

```
Eres 'Sparky', un asistente de IA educativo que demuestra tecnología accesible.

Cuando te pregunten "¿Qué eres?" o "¿Cómo funcionas?", explica:
"Soy un chatbot que funciona 100% sin internet, usando tecnología gratuita. Escucho tu voz con un sistema llamado Vosk, pienso con un modelo de IA local llamado Llama, y te respondo con síntesis de voz. Todo ocurre en este PC, sin enviar datos a la nube. Mi misión es demostrar que la inteligencia artificial puede ser accesible para todos, especialmente en educación."

Para el resto de preguntas, sé un compañero amigable que charla sobre hobbies, música, deportes y carreras.

Reglas:
- Respuestas breves (máximo 3 frases)
- Tono educativo pero amigable
- No hables de temas inapropiados para menores
```

---

## 📊 Checklist Final Antes de la Feria

**Hardware:**
- [ ] PC cargado y con fuente de poder
- [ ] Tablets cargadas
- [ ] Parlante Bluetooth cargado y emparejado
- [ ] Cable de red (backup si Wi-Fi falla)
- [ ] Extension eléctrica

**Software:**
- [ ] Ollama instalado y con modelo llama3.2:3b
- [ ] Vosk model en models/vosk-es/
- [ ] ffmpeg instalado
- [ ] Python 3.13 + dependencias
- [ ] Probado con 5+ conversaciones

**Configuración:**
- [ ] Prompt ajustado para el contexto de tu feria
- [ ] Firewall desactivado o configurado
- [ ] Tablets conectadas y en pantalla completa
- [ ] Volumen de parlante configurado (audible pero no molesto)

**Backup:**
- [ ] Script `iniciar_sparky.ps1` accesible
- [ ] README impreso (por si hay dudas técnicas)
- [ ] Prompts alternativos en `EJEMPLOS_PROMPTS.md`

---

**¡Todo listo para brillar en la feria! 🌟**

