from __future__ import annotations

import logging
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from queue import Queue

from sparky import config

_tts_queue: Queue[str | None] = Queue()
_worker_started = False
_piper_exec: str | None = None
_piper_available = False
_piper_warned = False


def init_piper() -> bool:
    """Detecta Piper y prepara el modelo."""
    global _piper_exec, _piper_available, _piper_warned
    if _piper_available and _piper_exec:
        return True

    _piper_exec = shutil.which("piper")
    if not _piper_exec:
        if not _piper_warned:
            logging.warning("Piper no encontrado en PATH. La voz quedará deshabilitada.")
            _piper_warned = True
        _piper_available = False
        return False

    if not config.VOICE_MODEL_PATH.exists():
        if not _piper_warned:
            logging.warning("Modelo Piper no encontrado en '%s'.", config.VOICE_MODEL_PATH)
            _piper_warned = True
        _piper_available = False
        return False

    _piper_available = True
    return True


def _tts_worker() -> None:
    global _piper_available
    while True:
        text = _tts_queue.get()
        if text is None:
            break
        if not init_piper():
            continue

        wav_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        wav_path = Path(wav_file.name)
        wav_file.close()
        cmd = [
            _piper_exec,
            "--model",
            str(config.VOICE_MODEL_PATH),
            "--output_file",
            str(wav_path),
        ]
        if config.VOICE_CONFIG_PATH.exists():
            cmd.extend(["--config", str(config.VOICE_CONFIG_PATH)])

        try:
            subprocess.run(cmd, input=text.encode("utf-8"), check=True, capture_output=True)
            python_exec = sys.executable
            play_script_path = config.ROOT_DIR / "play_audio.py"
            subprocess.run([python_exec, str(play_script_path), str(wav_path)], check=True, capture_output=True)
        except subprocess.CalledProcessError as exc:
            logging.error("Fallo generando audio: %s", exc.stderr.decode("utf-8", errors="ignore"))
            _piper_available = False
        except Exception as exc:
            logging.error("Error inesperado en TTS worker: %s", exc)
            _piper_available = False
        finally:
            try:
                wav_path.unlink(missing_ok=True)
            except Exception:
                pass


def speak(text: str) -> None:
    if not text:
        return
    global _worker_started
    if not _worker_started:
        threading.Thread(target=_tts_worker, daemon=True).start()
        _worker_started = True
    _tts_queue.put(text)


def shutdown() -> None:
    _tts_queue.put(None)


__all__ = ["speak", "init_piper", "shutdown"]
