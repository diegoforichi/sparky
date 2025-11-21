import logging
import random
import time
from typing import List

import gradio as gr
import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from sparky import config
from sparky.dialogue import process_turn, wave_html
from sparky.tts import init_piper, speak
from sparky.asr import init_asr

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="sparky.log",
    filemode="w",
    encoding="utf-8",
)
logging.getLogger("").addHandler(logging.StreamHandler())

config.setup_environment()
config.load_config()

MODEL_OPTIONS = [
    "llama3.2:1b",
    "llama3.2:3b",
    "gemini-2.0-flash",
    "gemini-2.5-flash",
    "gemini-flash-latest",
]

kiosco_css = """
footer { display: none !important; }
.gradio-container { width: 100% !important; max-width: 100% !important; }
"""

config_css = """
footer { display: none !important; }
"""


def handle_turn(history, audio_path, turns, profile):
    try:
        config.load_config()
        history = history if isinstance(history, list) else []
        profile_state = dict(profile or config.initial_profile())
        t = int(turns or 0)

        if t >= config.MAX_TURNS:
            yield history, wave_html("idle"), "✅ Sesión finalizada. Pulsa ‘Iniciar conversación’.", "", t, gr.update(value=None), profile_state
            return

        if not audio_path:
            yield history, wave_html("idle"), "🟢 Listo para escuchar", "", t, gr.update(value=None), profile_state
            return

        turns_remaining = max(0, config.MAX_TURNS - t)
        updated_history, profile_state, mode, transcript = process_turn(
            history,
            audio_path,
            profile_state,
            turns_remaining=turns_remaining,
        )
        new_turn = t + 1
        yield updated_history, wave_html(mode), "🗣️ Sparky está hablando...", transcript, new_turn, gr.update(value=None), profile_state

        if new_turn >= config.MAX_TURNS:
            time.sleep(1.2)
            yield updated_history, wave_html("idle"), "✅ Conversación finalizada. Pulsa ‘Iniciar conversación’.", transcript, new_turn, gr.update(value=None), profile_state
            return

        time.sleep(1.2)
        yield updated_history, wave_html("idle"), "🟢 Listo para escuchar", transcript, new_turn, gr.update(value=None), profile_state
    except Exception as exc:
        logging.exception("Error en handle_turn")
        history = history if isinstance(history, list) else []
        yield history, wave_html("idle"), f"🔴 Error: {exc}", "", turns or 0, gr.update(value=None), profile


def start_session():
    config.load_config()
    greeting = random.choice(["¡Hola! Soy Sparky", "Hola, soy Sparky", "¡Buenas! Soy Sparky"])
    prompt = f"{greeting}. ¿Cómo te llamas?"
    speak(prompt)
    return (
        [{"role": "assistant", "content": prompt}],
        wave_html("speaking"),
        "🟣 Sparky te hace una pregunta...",
        "",
        0,
        config.initial_profile(),
    )


def refresh_admin_form():
    config.load_config()
    return (
        config.MODEL_OLLAMA,
        config.GEMINI_API_KEY,
        config.SYSTEM_PROMPT,
        "\n".join(config.INITIAL_QUESTIONS),
        "\n".join(config.END_MESSAGES),
        config.MAX_TURNS,
    )


def save_admin_form(model, api_key, prompt, initial_text, end_text, max_turns):
    config.MODEL_OLLAMA = (model or config.DEFAULT_MODEL).strip()
    config.GEMINI_API_KEY = (api_key or "").strip()
    config.SYSTEM_PROMPT = prompt or config.SYSTEM_PROMPT

    initial_list = [s.strip() for s in (initial_text or "").splitlines() if s.strip()]
    end_list = [s.strip() for s in (end_text or "").splitlines() if s.strip()]
    config.INITIAL_QUESTIONS = initial_list or config.DEFAULT_INITIAL_QUESTIONS
    config.END_MESSAGES = end_list or config.DEFAULT_END_MESSAGES
    config.MAX_TURNS = int(max(1, min(20, max_turns or config.DEFAULT_MAX_TURNS)))

    voice_to_save = config.current_voice_selection()
    config.save_config_full(
        config.MODEL_OLLAMA,
        config.GEMINI_API_KEY,
        config.SYSTEM_PROMPT,
        config.INITIAL_QUESTIONS,
        config.END_MESSAGES,
        config.MAX_TURNS,
        voice_to_save,
    )
    return f"✅ Guardado exitoso — Modelo: `{config.MODEL_OLLAMA}`"


def build_kiosco_ui() -> gr.Blocks:
    with gr.Blocks(title="Sparky - Kiosco", css=kiosco_css, theme=gr.themes.Soft()) as demo:
        gr.Markdown("## 🎓 Sparky — Asistente Educativo\n**100% Offline y Gratuito**")
        html_wave = gr.HTML(wave_html("idle"))
        chatbot = gr.Chatbot(type="messages", show_label=False, height=500, bubble_full_width=False)
        turns_state = gr.Number(value=0, visible=False, precision=0)
        audio_input = gr.Audio(sources=["microphone"], type="filepath", label="Presiona el micrófono para hablar", show_label=True)
        status = gr.Markdown("🟢 **Listo para escuchar**", elem_id="status-box")
        said = gr.Textbox(visible=False)
        start_btn = gr.Button("🚀 Iniciar conversación", variant="primary")
        profile_state = gr.State(config.initial_profile())

        audio_input.stop_recording(
            fn=handle_turn,
            inputs=[chatbot, audio_input, turns_state, profile_state],
            outputs=[chatbot, html_wave, status, said, turns_state, audio_input, profile_state],
            concurrency_limit=2,
        )

        start_btn.click(
            fn=start_session,
            inputs=None,
            outputs=[chatbot, html_wave, status, said, turns_state, profile_state],
        )

        gr.HTML(
            """
<script>
let inactivityTimer;
const resetInactivity = () => {
  clearTimeout(inactivityTimer);
  const statusNow = document.getElementById('status-box');
  if (statusNow) statusNow.style.color = '';
  inactivityTimer = setTimeout(() => {
    const status = document.getElementById('status-box');
    if (status) {
      status.innerText = '⏰ ¿Sigues ahí? ¡Mantén presionado el botón para hablar!';
      status.style.color = '#FF6B9D';
    }
  }, 120000);
};
['click','touchstart','keydown'].forEach(evt => document.addEventListener(evt, resetInactivity));
resetInactivity();
</script>
"""
        )

    return demo.queue(max_size=32)


def build_admin_ui() -> gr.Blocks:
    with gr.Blocks(title="Sparky - Configuración", css=config_css, fill_width=True) as demo:
        gr.Markdown("## ⚙️ Configuración del Asistente")
        model_dropdown = gr.Dropdown(
            label="Modelo IA",
            choices=MODEL_OPTIONS,
            value=config.MODEL_OLLAMA,
            allow_custom_value=True,
            info="Selecciona un modelo local (Ollama) o un modelo de Google Gemini",
        )
        api_key_box = gr.Textbox(
            label="Gemini API Key",
            value=config.GEMINI_API_KEY,
            type="password",
            placeholder="Necesaria sólo para modelos gemini/*",
        )
        prompt_box = gr.Textbox(label="System Prompt", value=config.SYSTEM_PROMPT, lines=8)
        initial_box = gr.Textbox(label="Preguntas Rompehielos", value="\n".join(config.INITIAL_QUESTIONS), lines=4)
        end_box = gr.Textbox(label="Mensajes de Despedida", value="\n".join(config.END_MESSAGES), lines=4)
        max_turns_box = gr.Slider(label="Máximo de turnos", minimum=1, maximum=20, step=1, value=config.MAX_TURNS)
        save_btn = gr.Button("💾 Guardar Cambios", variant="primary")
        save_state = gr.Markdown("")

        save_btn.click(
            fn=save_admin_form,
            inputs=[model_dropdown, api_key_box, prompt_box, initial_box, end_box, max_turns_box],
            outputs=[save_state],
        )

        demo.load(
            fn=refresh_admin_form,
            inputs=None,
            outputs=[model_dropdown, api_key_box, prompt_box, initial_box, end_box, max_turns_box],
        )

        gr.Markdown(
            """
---
### 📋 Información rápida
- Kiosco: `http://localhost:7860/app`
- Configuración: `http://localhost:7860/admin`
- Gemini: selecciona un modelo `gemini-*` y pega tu API Key.
- IP Local: ejecuta `ipconfig` para compartir la app en la red.
            """
        )

    return demo


def start_uvicorn(host: str = "0.0.0.0", port: int = 7860) -> None:
    logging.info("Preparando servicios...")
    init_piper()
    init_asr()

    app = FastAPI()
    kiosk_ui = build_kiosco_ui()
    admin_ui = build_admin_ui()

    @app.get("/")
    def _root_redirect():
        return RedirectResponse(url="/app", status_code=307)

    gr.mount_gradio_app(app, kiosk_ui, path="/app")
    gr.mount_gradio_app(app, admin_ui, path="/admin")

    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_uvicorn()
