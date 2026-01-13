from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd
from openpyxl import load_workbook

from src.config.excel_config import (
    ALLOWED_EXCEL_EXTENSIONS,
    COPY_TIMESTAMP_FORMAT,
    DEFAULT_END_ROW,
    DEFAULT_START_ROW,
    EXCEL_HEADER_ROW,
    EXCEL_TARGET_COL_CONCEPT,
    EXCEL_TARGET_COL_TITLE,
)


@dataclass(frozen=True)
class ExcelRangeSelection:
    sheet_name: str
    start_row: int = DEFAULT_START_ROW
    end_row: int = DEFAULT_END_ROW


def is_excel_file(path: str | Path) -> bool:
    p = Path(path)
    return p.is_file() and p.suffix.lower() in ALLOWED_EXCEL_EXTENSIONS


def _is_file_locked_windows(path: Path) -> bool:
    """Devuelve True si el archivo parece estar bloqueado (típico cuando Excel lo tiene abierto)."""
    try:
        # Intento de apertura en modo append: en Windows suele fallar si Excel lo tiene abierto.
        with open(path, "a+b"):
            return False
    except PermissionError:
        return True


def ensure_writable_excel_path(original_path: str | Path) -> Path:
    """Si el archivo está abierto/bloqueado, crea una copia con fecha y devuelve la ruta de trabajo."""
    p = Path(original_path)
    if not p.exists():
        raise FileNotFoundError(f"No existe el archivo: {p}")

    if _is_file_locked_windows(p):
        ts = datetime.now().strftime(COPY_TIMESTAMP_FORMAT)
        copy_path = p.with_name(f"{p.stem}_copia_{ts}{p.suffix}")
        shutil.copy2(p, copy_path)
        return copy_path

    return p


def list_sheets(excel_path: str | Path) -> list[str]:
    xls = pd.ExcelFile(excel_path)
    return list(xls.sheet_names)


def read_range_as_dataframe(
    excel_path: str | Path,
    selection: ExcelRangeSelection,
) -> tuple[pd.DataFrame, list[int]]:
    """Lee la hoja con encabezado en fila 1 y recorta por rango de filas.

    Retorna (df_recortado, excel_row_numbers)
    - df_recortado: DataFrame con columnas según encabezado (fila 1)
    - excel_row_numbers: lista de números de fila Excel (1-index) por cada fila del df
    """

    if selection.start_row < EXCEL_HEADER_ROW + 1:
        raise ValueError(f"La fila inicial debe ser >= {EXCEL_HEADER_ROW + 1}")
    if selection.end_row < selection.start_row:
        raise ValueError("La fila final no puede ser menor que la fila inicial")

    df = pd.read_excel(
        excel_path,
        sheet_name=selection.sheet_name,
        header=EXCEL_HEADER_ROW - 1,  # pandas: header=0 => fila 1 de Excel
        engine="openpyxl",
    )

    # Conversión: df index 0 corresponde a Excel row 2 (porque header es fila 1)
    start_idx = selection.start_row - (EXCEL_HEADER_ROW + 1)
    end_idx = selection.end_row - (EXCEL_HEADER_ROW + 1)

    df_slice = df.iloc[start_idx : end_idx + 1].copy()

    excel_rows = [selection.start_row + i for i in range(len(df_slice))]
    return df_slice, excel_rows


def write_title_concept_to_excel(
    excel_path: str | Path,
    sheet_name: str,
    excel_row_numbers: Iterable[int],
    titles: Iterable[Optional[str]],
    concepts: Iterable[Optional[str]],
) -> None:
    """Escribe Título y Concepto en columnas E y F para cada fila (mismo orden)."""
    wb = load_workbook(excel_path)
    if sheet_name not in wb.sheetnames:
        raise ValueError(f"La hoja '{sheet_name}' no existe")

    ws = wb[sheet_name]

    for row, title, concept in zip(excel_row_numbers, titles, concepts):
        if title is None:
            title = ""
        if concept is None:
            concept = ""
        ws.cell(row=row, column=EXCEL_TARGET_COL_TITLE, value=title)
        ws.cell(row=row, column=EXCEL_TARGET_COL_CONCEPT, value=concept)

    wb.save(excel_path)


def open_file_in_os(path: str | Path) -> None:
    p = Path(path)
    if not p.exists():
        return
    try:
        os.startfile(str(p))  # type: ignore[attr-defined]
    except Exception:
        # si falla, no rompemos la ejecución
        return
