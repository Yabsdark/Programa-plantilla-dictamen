"""PyInstaller runtime hook.

En algunos servidores existen variables de entorno globales (p.ej. PYTHONHOME/PYTHONPATH)
que interfieren con el intérprete embebido de PyInstaller y provocan:
- "Failed to start embedded python interpreter!"

Este hook las limpia para asegurar que la app use su runtime empacado.
"""

from __future__ import annotations

import os


for key in (
    "PYTHONHOME",
    "PYTHONPATH",
    "PYTHONNOUSERSITE",
    "PYTHONUSERBASE",
    "TCL_LIBRARY",
    "TK_LIBRARY",
):
    os.environ.pop(key, None)
