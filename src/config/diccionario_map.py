"""Mapeo de Título -> lista de Conceptos.

Fuente: `src/config/diccionario.py`

Nota: Los nombres de variables no coinciden 1:1 con los textos del combobox,
por eso se define un mapeo explícito.
"""

from __future__ import annotations

from . import diccionario

TITLE_OPTIONS = list(diccionario.Titulos)

TITLE_TO_CONCEPTS: dict[str, list[str]] = {
    "Renumeraciones": list(diccionario.Renumeraciones),
    "PRESTACIONES AL PERSONAL": list(diccionario.Prestaciones_al_personal),
    "IMPUESTOS Y APORTACIONES SOBRE SUELDOS Y SALARIOS": list(
        diccionario.Impuestos_y_aportaciones_sobre_sueldos_y_salarios
    ),
    "Honorarios": list(diccionario.Honorarios),
    "Arrendamientos": list(diccionario.ARRENDAMIENTOS),
    "DEPRECIACIONES Y AMORTIZACIONES": list(diccionario.DEPRECIACIONES_Y_AMORTIZACIONES),
    "Otros gastos": list(diccionario.Otros_gastos),
}

# Opcional: un valor vacío para representar "sin selección"
EMPTY_OPTION = ""
