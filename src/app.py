from __future__ import annotations

import sys
from pathlib import Path


# Soporta ejecución directa: `python src/app.py`
# (cuando se ejecuta así, la raíz del proyecto no siempre está en sys.path)
_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


from src.view.main_form import run_app


if __name__ == "__main__":
    run_app()
