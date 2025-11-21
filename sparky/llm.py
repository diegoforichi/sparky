from __future__ import annotations

import logging
import random
from typing import List, Tuple, Dict, Optional

import ollama
import google.generativeai as genai

from sparky import config
from sparky.tts import speak

FEW_SHOTS: List[Tuple[str, str]] = [
    ("Hola", "¡Hola! Soy Sparky 😊."),
]
BLOCK = ["violencia", "drogas", "sexo"]


def build_messages(
    user_text: str,
    history: List[Tuple[str, str]],
    profile: Optional[dict] = None,
    turns_remaining: Optional[int] = None,
) -> List[Dict[str, str]]:
    config.load_config()
    messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]
    if profile and profile.get("name"):
        messages.append({"role": "system", "content": f"El usuario se llama {profile['name']}."})
    for user_msg, bot_msg in FEW_SHOTS:
        messages.extend([
            {"role": "user", "content": user_msg},
            {"role": "assistant", "content": bot_msg},
        ])
    for user_msg, bot_msg in history[-8:]:
        messages.extend([
            {"role": "user", "content": user_msg},
            {"role": "assistant", "content": bot_msg},
        ])
    if turns_remaining is not None and turns_remaining <= 1:
        messages.append(
            {
                "role": "system",
                "content": (
                    "Este es tu último turno antes de despedirte. "
                    "Responde en una sola frase, menciona algo positivo de lo que charlaron "
                    "y no hagas preguntas nuevas. El sistema se despedirá enseguida."
                ),
            }
        )

    messages.append({"role": "user", "content": user_text})
    return messages


def normalize_gemini_model(name: str) -> str:
    alias = name.lower().replace("google/", "")
    mapping = {
        "gemini-pro": "gemini-2.0-flash",
        "gemini": "gemini-2.0-flash",
        "gemini-1.5-flash": "gemini-2.0-flash",
        "gemini-1.5-pro": "gemini-2.5-flash",
        "gemini-flash": "gemini-2.0-flash",
        "gemini-2.0-flash": "gemini-2.0-flash",
        "gemini-2.5-flash": "gemini-2.5-flash",
        "gemini-flash-latest": "gemini-flash-latest",
    }
    return mapping.get(alias, alias)


def ask_llm_stream(
    user_text: str,
    history: List[Tuple[str, str]],
    profile: Optional[dict] = None,
    turns_remaining: Optional[int] = None,
) -> str:
    model_lower = config.MODEL_OLLAMA.lower()
    try:
        delimiters = {".", "?", "!", ";", ":", "\n"}
        buffer = ""
        full_response = ""

        def flush_buffer(force: bool = False) -> None:
            nonlocal buffer
            text = buffer.strip()
            if len(text) <= 4:
                return
            if force:
                speak(text)
                buffer = ""
                return

            last_cut = -1
            for idx, char in enumerate(buffer):
                if char in delimiters and (idx == len(buffer) - 1 or buffer[idx + 1] == " "):
                    last_cut = idx
            if last_cut >= 0:
                chunk = buffer[: last_cut + 1].strip()
                if len(chunk) > 4:
                    speak(chunk)
                buffer = buffer[last_cut + 1 :]
            elif len(text) > 160:
                speak(text)
                buffer = ""

        if model_lower.startswith("google/") or "gemini" in model_lower:
            if not config.GEMINI_API_KEY:
                return "Error: API Key de Gemini no configurada."

            genai.configure(api_key=config.GEMINI_API_KEY)
            model_name = normalize_gemini_model(config.MODEL_OLLAMA)
            model = genai.GenerativeModel(model_name)

            chat_history = []
            context_msg = f"{config.SYSTEM_PROMPT}\n"
            if profile and profile.get("name"):
                context_msg += f"El usuario se llama {profile['name']}.\n"
            for u, b in FEW_SHOTS + history[-6:]:
                chat_history.append({"role": "user", "parts": [u]})
                chat_history.append({"role": "model", "parts": [b]})

            if turns_remaining is not None and turns_remaining <= 1:
                context_msg += (
                    "\nEste es tu último turno antes de despedirte. "
                    "Responde en una sola frase, menciona algo positivo de lo que hablaron "
                    "y no hagas preguntas nuevas. El sistema se despedirá luego."
                )

            chat = model.start_chat(history=chat_history)
            response_stream = chat.send_message(context_msg + user_text, stream=True)
            for chunk in response_stream:
                content = chunk.text
                buffer += content
                full_response += content
                if any(char in content for char in delimiters):
                    flush_buffer()
        else:
            stream = ollama.chat(
                model=config.MODEL_OLLAMA,
                messages=build_messages(user_text, history, profile, turns_remaining),
                stream=True,
            )
            for chunk in stream:
                content = chunk["message"]["content"]
                buffer += content
                full_response += content
                if any(char in content for char in delimiters):
                    flush_buffer()

        flush_buffer(force=True)

        return full_response.strip()
    except Exception as exc:
        logging.error(f"Error conectando con LLM: {exc}")
        msg = str(exc)
        if "not found" in msg.lower() and not model_lower.startswith("gemini"):
            return f"El modelo `{config.MODEL_OLLAMA}` no está disponible en Ollama. Ejecutá `ollama pull {config.MODEL_OLLAMA}` e inténtalo nuevamente."
        return f"Error conectando con LLM: {msg}"


def ask_llm(user_text: str, history: List[Tuple[str, str]], profile: Optional[dict] = None) -> str:
    return ask_llm_stream(user_text, history, profile)


def safety_redirect(text: str) -> str | None:
    lowered = (text or "").lower()
    if any(word in lowered for word in BLOCK):
        return "Ese tema no puedo discutirlo. ¿Qué te gusta estudiar o hacer en tu tiempo libre?"
    return None


def history_dicts_to_pairs(history: List[dict]) -> List[Tuple[str, str]]:
    pairs: List[Tuple[str, str]] = []
    last_user: Optional[str] = None
    for msg in history:
        role = msg.get("role")
        content = str(msg.get("content") or "")
        if role == "user":
            last_user = content
        elif role == "assistant" and last_user is not None:
            pairs.append((last_user, content))
            last_user = None
    if last_user is not None:
        pairs.append((last_user, ""))
    return pairs


__all__ = [
    "ask_llm_stream",
    "ask_llm",
    "build_messages",
    "normalize_gemini_model",
    "safety_redirect",
    "history_dicts_to_pairs",
]
