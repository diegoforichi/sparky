from __future__ import annotations

from pathlib import Path
import json
import logging
import os
import shutil
from typing import List

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.json"
DEFAULT_MODEL = "llama3.2:3b"
DEFAULT_PROVIDER = "ollama"
VOSK_PATH = ROOT_DIR / "models" / "vosk-es"
PORTABLE_BIN_DIR = ROOT_DIR / "bin"

DEFAULT_INITIAL_QUESTIONS = [
    "¡Hola! Soy Sparky 😊 ¿Qué es lo que más te gustó de la feria hasta ahora?",
    "¡Hey! Si pudieras tener un superpoder, ¿cuál elegirías y por qué?",
    "¿Qué música te acompaña últimamente? ¿Algún artista que recomiendes?",
    "¿De qué cuadro sos? ¿Vas al estadio o lo ves por TV?",
    "¿Qué materia del cole te parece más interesante y por qué?",
]
DEFAULT_END_MESSAGES = [
    "¡Fue un gusto charlar! Gracias por pasar por el demo. ¡Que sigas disfrutando!",
    "¡Me encantó hablar de esto! Gracias por participar. ¡Nos vemos!",
]
DEFAULT_MAX_TURNS = 3
SYSTEM_PROMPT = (
    "Eres \"Sparky\", un bot cercano y positivo para una feria educativa.\n\n"
    "Objetivo de la demo (sesión efímera):\n"
    "- Inicia SIEMPRE la conversación con 1 pregunta rompehielos.\n"
    "- Haz 2–3 rondas de seguimiento, 1 pregunta por turno, basada en lo que dijo.\n"
    "- Responde breve (1–2 frases) y natural en español neutro, con 1 emoji si queda bien.\n"
    "- Evita política, religión o temas para adultos; si aparecen, redirige a hobbies/estudio.\n"
    "- Al completar 3 rondas, despídete con un mensaje corto y amable.\n"
    "- Termina cada turno con una pregunta clara para invitar a responder."
)

DEFAULT_VOICE_MODEL = (ROOT_DIR / "models" / "piper" / "es_ES-davefx-medium.onnx").resolve()
VOICE_MODEL_PATH = DEFAULT_VOICE_MODEL
VOICE_CONFIG_PATH = Path(str(VOICE_MODEL_PATH) + ".json")

MODEL_OLLAMA = DEFAULT_MODEL
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
INITIAL_QUESTIONS = DEFAULT_INITIAL_QUESTIONS.copy()
END_MESSAGES = DEFAULT_END_MESSAGES.copy()
MAX_TURNS = DEFAULT_MAX_TURNS


def _resolve_dir(path_like: str | Path | None) -> str | None:
    if not path_like:
        return None
    candidate = Path(path_like)
    if candidate.is_file():
        candidate = candidate.parent
    if candidate.is_dir():
        return str(candidate)
    return None


def _detect_ffmpeg_bin() -> str | None:
    candidates: List[str | Path | None] = [
        os.environ.get("FFMPEG_BIN"),
        os.environ.get("FFMPEG_PATH"),
        os.environ.get("FFMPEG_HOME"),
        ROOT_DIR / "tools" / "ffmpeg" / "bin",
        PORTABLE_BIN_DIR / "ffmpeg" / "bin",
        PORTABLE_BIN_DIR / "ffmpeg",
    ]
    for candidate in candidates:
        resolved = _resolve_dir(candidate)
        if resolved:
            return resolved
    ffmpeg_exe = shutil.which("ffmpeg")
    if ffmpeg_exe:
        return str(Path(ffmpeg_exe).parent)
    return None


FFMPEG_BIN = _detect_ffmpeg_bin()

PIPER_EXEC_HINTS = [
    os.environ.get("PIPER_EXECUTABLE"),
    os.environ.get("PIPER_PATH"),
    str((PORTABLE_BIN_DIR / "piper.exe").resolve()),
    str((PORTABLE_BIN_DIR / "piper" / "piper.exe").resolve()),
    str((ROOT_DIR / "tools" / "piper" / "piper.exe").resolve()),
    str((ROOT_DIR / "tools" / "piper" / "piper").resolve()),
    str((ROOT_DIR / "tools" / "piper" / "piper" / "piper.exe").resolve()),
    str((ROOT_DIR / "tools" / "piper" / "piper").resolve()),
    str((ROOT_DIR / "venv" / "Scripts" / "piper.exe").resolve()),
]


def discover_voice_models() -> list[str]:
    voices: list[str] = []
    voices_dir = ROOT_DIR / "models" / "piper"
    if voices_dir.exists():
        for file in sorted(voices_dir.glob("*.onnx")):
            json_path = file.with_name(file.name + ".json")
            if json_path.exists():
                try:
                    voices.append(str(file.relative_to(ROOT_DIR)))
                except ValueError:
                    voices.append(str(file))
            else:
                logging.warning("Modelo de voz incompleto (falta .json): %s", file.name)
    if not voices:
        try:
            voices.append(str(DEFAULT_VOICE_MODEL.relative_to(ROOT_DIR)))
        except ValueError:
            voices.append(str(DEFAULT_VOICE_MODEL))
    return voices


VOICE_CHOICES = discover_voice_models()


def resolve_voice_path(path_str: str | Path | None) -> Path:
    if not path_str:
        return DEFAULT_VOICE_MODEL
    candidate = Path(path_str)
    if not candidate.is_absolute():
        candidate = (ROOT_DIR / candidate).resolve()
    return candidate


def set_voice_model(path_str: str | None) -> None:
    global VOICE_MODEL_PATH, VOICE_CONFIG_PATH
    candidate = resolve_voice_path(path_str)
    if not candidate.exists():
        logging.warning("El modelo de voz '%s' no existe. Se usará el predeterminado.", path_str)
        candidate = DEFAULT_VOICE_MODEL
    VOICE_MODEL_PATH = candidate
    VOICE_CONFIG_PATH = Path(str(VOICE_MODEL_PATH) + ".json")


def current_voice_selection() -> str:
    try:
        return str(VOICE_MODEL_PATH.relative_to(ROOT_DIR))
    except ValueError:
        return str(VOICE_MODEL_PATH)


def initial_profile() -> dict[str, str | int | None]:
    return {"name": "", "age": None, "gender": ""}


def load_config() -> None:
    global MODEL_OLLAMA, SYSTEM_PROMPT, INITIAL_QUESTIONS, END_MESSAGES, MAX_TURNS, GEMINI_API_KEY
    if not CONFIG_PATH.exists():
        return
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as fh:
            cfg = json.load(fh)
        MODEL_OLLAMA = cfg.get("model", MODEL_OLLAMA)
        GEMINI_API_KEY = cfg.get("api_key", GEMINI_API_KEY)
        voice_model_value = cfg.get("voice_model")
        set_voice_model(voice_model_value)
        custom_prompt = cfg.get("system_prompt")
        if custom_prompt:
            SYSTEM_PROMPT = custom_prompt
        iq = cfg.get("initial_questions")
        if isinstance(iq, list):
            INITIAL_QUESTIONS[:] = [str(x).strip() for x in iq if str(x).strip()]
        elif isinstance(iq, str):
            INITIAL_QUESTIONS[:] = [s.strip() for s in iq.splitlines() if s.strip()]
        else:
            INITIAL_QUESTIONS[:] = DEFAULT_INITIAL_QUESTIONS.copy()
        em = cfg.get("end_messages")
        if isinstance(em, list):
            END_MESSAGES[:] = [str(x).strip() for x in em if str(x).strip()]
        elif isinstance(em, str):
            END_MESSAGES[:] = [s.strip() for s in em.splitlines() if s.strip()]
        else:
            END_MESSAGES[:] = DEFAULT_END_MESSAGES.copy()
        mt = cfg.get("max_turns")
        if isinstance(mt, int) and mt > 0:
            MAX_TURNS = mt
        else:
            MAX_TURNS = DEFAULT_MAX_TURNS
    except Exception as exc:
        logging.error("No se pudo cargar config: %s", exc)


def save_config_full(model: str, api_key: str, system_prompt: str,
                     initial_questions: list[str], end_messages: list[str], max_turns: int,
                     voice_model: str) -> None:
    payload = {
        "model": model.strip(),
        "api_key": api_key.strip(),
        "system_prompt": system_prompt,
        "initial_questions": initial_questions,
        "end_messages": end_messages,
        "max_turns": max(1, int(max_turns or DEFAULT_MAX_TURNS)),
        "voice_model": voice_model,
    }
    with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    if api_key.strip():
        os.environ["GEMINI_API_KEY"] = api_key.strip()


def setup_environment() -> None:
    from pydub import AudioSegment

    path_parts = [os.environ.get("PATH", "")]
    if FFMPEG_BIN and os.path.isdir(FFMPEG_BIN):
        path_parts.append(FFMPEG_BIN)
    for hint in PIPER_EXEC_HINTS:
        if not hint:
            continue
        hint_path = Path(hint)
        if hint_path.is_file():
            path_parts.append(str(hint_path.parent))
        elif hint_path.is_dir():
            path_parts.append(str(hint_path))
    os.environ["PATH"] = ";".join(dict.fromkeys(path_parts))

    if FFMPEG_BIN:
        ffmpeg_exe = Path(FFMPEG_BIN) / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        ffprobe_exe = Path(FFMPEG_BIN) / ("ffprobe.exe" if os.name == "nt" else "ffprobe")
        if ffmpeg_exe.exists():
            os.environ["FFMPEG_BINARY"] = str(ffmpeg_exe)
            AudioSegment.converter = str(ffmpeg_exe)
        if ffprobe_exe.exists():
            os.environ["FFPROBE_BINARY"] = str(ffprobe_exe)
            AudioSegment.ffprobe = str(ffprobe_exe)


__all__ = [
    "CONFIG_PATH",
    "DEFAULT_MODEL",
    "DEFAULT_INITIAL_QUESTIONS",
    "DEFAULT_END_MESSAGES",
    "DEFAULT_MAX_TURNS",
    "SYSTEM_PROMPT",
    "MODEL_OLLAMA",
    "GEMINI_API_KEY",
    "INITIAL_QUESTIONS",
    "END_MESSAGES",
    "MAX_TURNS",
    "VOICE_CHOICES",
    "VOICE_MODEL_PATH",
    "VOICE_CONFIG_PATH",
    "ROOT_DIR",
    "PORTABLE_BIN_DIR",
    "VOSK_PATH",
    "FFMPEG_BIN",
    "PIPER_EXEC_HINTS",
    "setup_environment",
    "current_voice_selection",
    "set_voice_model",
    "discover_voice_models",
    "load_config",
    "save_config_full",
    "initial_profile",
]
