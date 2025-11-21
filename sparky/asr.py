from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from vosk import KaldiRecognizer, Model
from pydub import AudioSegment
from pydub.silence import detect_nonsilent

from sparky import config

_vosk_model: Model | None = None


def init_asr() -> Model:
    global _vosk_model
    if _vosk_model is not None:
        return _vosk_model
    if not os.path.isdir(config.VOSK_PATH):
        raise RuntimeError(
            f"Modelo de Vosk no encontrado en '{config.VOSK_PATH}'. Descarga uno en español y colócalo allí."
        )
    _vosk_model = Model(str(config.VOSK_PATH))
    return _vosk_model


def transcribe_wav(path_wav: str) -> str:
    if not path_wav:
        return ""
    init_asr()
    try:
        audio = AudioSegment.from_file(path_wav)
        audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
        try:
            nonsilent = detect_nonsilent(audio, min_silence_len=200, silence_thresh=audio.dBFS - 16, seek_step=10)
            if nonsilent:
                start = max(0, nonsilent[0][0] - 50)
                end = min(len(audio), nonsilent[-1][1] + 50)
                audio = audio[start:end]
        except Exception:
            pass

        if audio.duration_seconds < 0.4:
            return ""

        recognizer = KaldiRecognizer(_vosk_model, 16000)
        recognizer.SetWords(False)
        raw = audio.raw_data
        chunk = 4000
        for i in range(0, len(raw), chunk):
            recognizer.AcceptWaveform(raw[i:i+chunk])
        result = json.loads(recognizer.FinalResult())
        return (result.get("text") or "").strip()
    except Exception as exc:
        logging.error(f"ASR error: {exc}")
        return ""


__all__ = ["transcribe_wav", "init_asr"]
