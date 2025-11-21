import json
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path
from urllib import request, error

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from feria_bot import start_uvicorn

CONFIG_PATH = BASE_DIR / "config.json"
APP_URL = "http://127.0.0.1:7860/app"
ADMIN_URL = "http://127.0.0.1:7860/admin"
OLLAMA_HOST = "http://127.0.0.1:11434/api/tags"


def read_model() -> str:
    default_model = "llama3.2:3b"
    if not CONFIG_PATH.exists():
        return default_model
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default_model
    return data.get("model") or default_model


def ensure_ollama_available() -> None:
    try:
        subprocess.run(
            ["ollama", "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
            text=True,
        )
    except FileNotFoundError:
        print("WARNING: No se encontró el comando 'ollama'. Instálalo desde https://ollama.com e inténtalo de nuevo.")
        input("Presiona Enter para salir...")
        sys.exit(1)
    except subprocess.CalledProcessError as exc:
        print("WARNING: Error ejecutando 'ollama --version':", exc.stderr or exc)
        input("Presiona Enter para salir...")
        sys.exit(1)


def ensure_ollama_service(timeout: int = 15) -> None:
    for _ in range(timeout):
        try:
            request.urlopen(OLLAMA_HOST, timeout=1.5)
            return
        except error.URLError:
            time.sleep(1)
    print("WARNING: No se pudo conectar con Ollama en http://127.0.0.1:11434.")
    print("Abre la aplicación de Ollama y asegúrate de que el servicio esté iniciado.")
    input("Presiona Enter para salir...")
    sys.exit(1)


def ensure_model_available(model: str) -> None:
    try:
        result = subprocess.run(
            ["ollama", "list"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        print("WARNING: No se pudo listar modelos instalados de Ollama:", exc.stderr or exc)
        input("Presiona Enter para salir...")
        sys.exit(1)

    installed = {line.split()[0] for line in result.stdout.splitlines() if line.strip()}
    if model in installed:
        return

    print(f"Descargando modelo '{model}' con Ollama (una sola vez, puede tardar)...")
    pull = subprocess.run(["ollama", "pull", model])
    if pull.returncode != 0:
        print(f"WARNING: No se pudo descargar el modelo '{model}'.")
        input("Presiona Enter para salir...")
        sys.exit(1)


def _open_in_edge(url: str) -> None:
    """Intenta abrir la URL en Microsoft Edge; si falla, usa el navegador por defecto."""
    try:
        # Windows: 'start msedge <url>'
        subprocess.Popen(["start", "msedge", url], shell=True)
    except Exception:
        webbrowser.open(url)


def open_browser_when_ready() -> None:
    for _ in range(60):
        try:
            request.urlopen(APP_URL, timeout=2)
            _open_in_edge(APP_URL)
            _open_in_edge(ADMIN_URL)
            print(f"Sparky listo en {APP_URL} y {ADMIN_URL}")
            return
        except Exception:
            time.sleep(1)
    print(f"WARNING: No se pudo abrir automáticamente {APP_URL}. Ábrelo manualmente en el navegador.")


def main() -> None:
    print("=== Sparky Launcher ===")
    model = read_model()
    print(f"Modelo configurado: {model}")

    ensure_ollama_available()
    ensure_ollama_service()
    ensure_model_available(model)

    opener = threading.Thread(target=open_browser_when_ready, daemon=True)
    opener.start()

    try:
        start_uvicorn()
    except KeyboardInterrupt:
        print("\nSparky detenido por el usuario.")


if __name__ == "__main__":
    main()

