from __future__ import annotations

import ctypes
import traceback
import sys
from pathlib import Path
from multiprocessing import freeze_support


# Soporta ejecución directa: `python src/app.py`
# (cuando se ejecuta así, la raíz del proyecto no siempre está en sys.path)
_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

def _log_path() -> Path:
    # En modo PyInstaller (frozen), el log se escribe junto al .exe.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).with_suffix(".log")
    return _PROJECT_ROOT / "app.log"


def _show_fatal_error(message: str) -> None:
    try:
        ctypes.windll.user32.MessageBoxW(0, message, "Dictamen - Error", 0x10)  # type: ignore[attr-defined]
    except Exception:
        # Fallback: no rompemos si no hay UI disponible.
        pass


def main() -> None:
    freeze_support()
    try:
        from src.view.main_form import run_app

        run_app()
    except Exception:
        log_file = _log_path()
        details = traceback.format_exc()
        try:
            log_file.write_text(details, encoding="utf-8", errors="replace")
        except Exception:
            # Si ni siquiera podemos escribir el log, mostramos el traceback parcial.
            log_file = Path("(no se pudo escribir el log)")

        _show_fatal_error(
            "Ocurrió un error al iniciar la aplicación.\n\n"
            f"Log: {log_file}\n\n"
            "Si estás en un servidor, revisa antivirus/EDR y archivos bloqueados."
        )


if __name__ == "__main__":
    main()
