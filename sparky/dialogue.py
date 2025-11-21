from __future__ import annotations

import random
import time
import logging
from typing import List, Tuple, Dict

from sparky import config
from sparky.asr import transcribe_wav
from sparky.llm import ask_llm_stream, safety_redirect, history_dicts_to_pairs
from sparky.tts import speak
from sparky.utils import extract_name


def wave_html(mode: str = "idle") -> str:
    colors = {
        "idle": "#CBD5E0",
        "processing": "#6C63FF",
        "speaking": "#4ECDC4",
    }
    speeds = {
        "idle": "2.5s",
        "processing": "0.8s",
        "speaking": "0.5s",
    }
    color = colors.get(mode, "#CBD5E0")
    speed = speeds.get(mode, "2.5s")
    bars = "".join(f'<span class="wave-bar" style="--i:{i}"></span>' for i in range(1, 25))
    return f"""
<div class="wave-container">
  <style>
    .wave-container {{
      display: flex;
      justify-content: center;
      align-items: flex-end;
      height: 70px;
      gap: 3px;
      padding: 12px 0;
      background: linear-gradient(135deg, #F7F9FC 0%, #EDF2F7 100%);
      border-radius: 12px;
    }}
    .wave-bar {{
      width: 8px;
      background: {color};
      border-radius: 4px;
      height: 14px;
      animation: wave-bounce {speed} infinite ease-in-out;
      animation-delay: calc(var(--i) * -0.05s);
      box-shadow: 0 2px 4px rgba(0,0,0,0.12);
    }}
    @keyframes wave-bounce {{
      0%, 100% {{ height: 14px; opacity: 0.55; }}
      50% {{ height: 60px; opacity: 1; }}
    }}
  </style>
  {bars}
</div>
"""


def process_turn(
    history: List[Dict],
    audio_path: str | None,
    profile: dict,
    turns_remaining: int,
) -> tuple[List[Dict], dict, str, str]:
    try:
        history = list(history or [])
        profile = dict(profile or config.initial_profile())

        transcript = transcribe_wav(audio_path) if audio_path else ""
        if not transcript:
            message = "No te escuché bien, ¿puedes repetir?"
            speak(message)
            history.append({"role": "assistant", "content": message})
            return history, profile, "idle", ""

        legacy_history = history_dicts_to_pairs(history)

        if not profile.get("name"):
            extracted = extract_name(transcript)
            if extracted:
                profile["name"] = extracted
                choices = config.INITIAL_QUESTIONS or config.DEFAULT_INITIAL_QUESTIONS
                seed = random.choice(choices)
                reply = f"Encantado, {extracted}. {seed}"
                speak(reply)
                history.extend([
                    {"role": "user", "content": transcript},
                    {"role": "assistant", "content": reply},
                ])
                return history, profile, "speaking", transcript

        redirect_in = safety_redirect(transcript)
        if redirect_in:
            speak(redirect_in)
            history.extend([
                {"role": "user", "content": transcript},
                {"role": "assistant", "content": redirect_in},
            ])
            return history, profile, "speaking", transcript

        if turns_remaining <= 1:
            reply = _build_manual_close(transcript, profile)
            speak(reply)
        else:
            reply = ask_llm_stream(
                transcript,
                legacy_history,
                profile,
                turns_remaining=turns_remaining,
            )

        redirect_out = safety_redirect(reply)
        if redirect_out:
            reply = redirect_out

        history.extend([
            {"role": "user", "content": transcript},
            {"role": "assistant", "content": reply},
        ])
        return history, profile, "speaking", transcript
    except Exception as exc:
        error_msg = f"Error: {type(exc).__name__}: {exc}"
        history = list(history or [])
        history.append({"role": "system", "content": error_msg})
        logging.exception("Error en process_turn")
        return history, profile, "idle", error_msg


def _build_manual_close(last_user_text: str, profile: dict) -> str:
    name = (profile.get("name") or "").strip()
    farewells = config.END_MESSAGES or config.DEFAULT_END_MESSAGES
    message = random.choice(farewells)
    if name:
        return f"{name}, {message}"
    return message


__all__ = ["process_turn", "wave_html"]
