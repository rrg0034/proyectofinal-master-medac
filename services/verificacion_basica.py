import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def get_json(path: str):
    with urllib.request.urlopen(f"http://127.0.0.1:8000{path}", timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def get_status(path: str):
    with urllib.request.urlopen(f"http://127.0.0.1:8000{path}", timeout=10) as response:
        return response.status


def main():
    python = ROOT / "venv" / "Scripts" / "python.exe"
    if not python.exists():
        python = Path(sys.executable)

    proceso = subprocess.Popen(
        [str(python), "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(30):
            try:
                if get_json("/")["msg"] == "API funcionando":
                    break
            except Exception:
                time.sleep(0.5)
        else:
            raise RuntimeError("La API no ha arrancado en 15 segundos")

        tronos = get_json("/tronos")
        assert len(tronos) >= 3, "Debe haber al menos 3 tronos demo"
        tallaje = get_json("/tronos/3/tallaje")
        assert tallaje["metricas"]["asignados"] > 0, "El tallaje debe tener asignaciones"
        assert get_status("/tronos/3/mapa") == 200, "El mapa debe renderizar"
        print("Verificacion OK: API, tallaje y mapa funcionan.")
    finally:
        proceso.terminate()
        proceso.wait(timeout=10)


if __name__ == "__main__":
    main()
