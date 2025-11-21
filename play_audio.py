import os
import shutil
import sys
import time
from pathlib import Path

try:
    import winsound
except ImportError:
    winsound = None

BASE_DIR = Path(__file__).resolve().parent
PORTABLE_BIN = BASE_DIR / "bin"


def _resolve_exe(path_like: str | Path | None) -> str | None:
    if not path_like:
        return None
    candidate = Path(path_like)
    if candidate.is_dir():
        return None
    if candidate.exists():
        return str(candidate)
    return None


def _find_ffmpeg() -> tuple[str | None, str | None]:
    env_candidates = [
        os.environ.get("FFMPEG_BINARY"),
        os.environ.get("FFMPEG_PATH"),
        os.environ.get("FFMPEG_HOME"),
    ]
    for env_path in env_candidates:
        resolved = _resolve_exe(env_path)
        if resolved:
            ffprobe = Path(resolved).with_name("ffprobe.exe")
            return resolved, str(ffprobe) if ffprobe.exists() else None

    file_candidates = [
        PORTABLE_BIN / "ffmpeg.exe",
        PORTABLE_BIN / "ffmpeg" / "ffmpeg.exe",
        PORTABLE_BIN / "ffmpeg" / "bin" / "ffmpeg.exe",
        BASE_DIR / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe",
    ]
    for candidate in file_candidates:
        if candidate.exists():
            ffprobe = candidate.parent / "ffprobe.exe"
            return str(candidate), str(ffprobe) if ffprobe.exists() else None

    ffmpeg_exe = shutil.which("ffmpeg")
    if ffmpeg_exe:
        ffprobe_guess = Path(ffmpeg_exe).with_name("ffprobe.exe")
        return ffmpeg_exe, str(ffprobe_guess) if ffprobe_guess.exists() else None
    return None, None


def play_audio(path: str) -> None:
    """Reproduce un WAV usando winsound (Windows nativo)."""
    if not path:
        return
    try:
        if winsound:
            winsound.PlaySound(path, winsound.SND_FILENAME)
        else:
            from pydub import AudioSegment
            from pydub.playback import play as pydub_play

            ffmpeg_exe, ffprobe_exe = _find_ffmpeg()
            if ffmpeg_exe:
                os.environ["FFMPEG_BINARY"] = ffmpeg_exe
                AudioSegment.converter = ffmpeg_exe
            if ffprobe_exe:
                os.environ["FFPROBE_BINARY"] = ffprobe_exe
                AudioSegment.ffprobe = ffprobe_exe

            song = AudioSegment.from_wav(path)
            pydub_play(song)
    except Exception as exc:
        print(f"Error reproduciendo audio: {exc}", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        play_audio(sys.argv[1])
    else:
        time.sleep(1)
