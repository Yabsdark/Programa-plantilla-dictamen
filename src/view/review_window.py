from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pandas as pd

from src.config import ui_config
from src.config.diccionario_map import EMPTY_OPTION, TITLE_OPTIONS, TITLE_TO_CONCEPTS
from src.controller.excel_controller import open_file_in_os, write_title_concept_to_excel


@dataclass
class RowSelectionWidgets:
    title_var: tk.StringVar
    concept_var: tk.StringVar
    title_combo: ttk.Combobox
    concept_combo: ttk.Combobox


class ReviewWindow(tk.Toplevel):
    def __init__(
        self,
        parent: tk.Misc,
        excel_path: Path,
        sheet_name: str,
        df: pd.DataFrame,
        excel_row_numbers: list[int],
    ) -> None:
        super().__init__(parent)

        ui_config.apply_theme(self)

        self.title("Revisión de datos")
        self.geometry(ui_config.REVIEW_WINDOW_SIZE)

        self._excel_path = excel_path
        self._sheet_name = sheet_name
        self._df = df
        self._excel_row_numbers = excel_row_numbers

        self._row_widgets: list[RowSelectionWidgets] = []

        self._build_ui()

        # Ventana modal ligera
        self.transient(parent)
        self.grab_set()

    def _build_ui(self) -> None:
        pad = ui_config.PADDING

        root = ttk.Frame(self, padding=pad)
        root.pack(fill=tk.BOTH, expand=True)

        info = ttk.Label(
            root,
            text=f"Archivo: {self._excel_path.name} | Hoja: {self._sheet_name}",
        )
        info.pack(anchor="w", pady=(0, pad))

        # Canvas + scrollbars para tabla
        canvas = tk.Canvas(root, highlightthickness=0, bg=ui_config.COLOR_FONDO)
        vsb = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
        hsb = ttk.Scrollbar(root, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        table_frame = ttk.Frame(canvas)
        window_id = canvas.create_window((0, 0), window=table_frame, anchor="nw")

        def _on_frame_configure(_: object) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(_: object) -> None:
            canvas.itemconfig(window_id, width=canvas.winfo_width())

        table_frame.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        # Encabezados
        columns = list(self._df.columns)
        for col_idx, col_name in enumerate(columns):
            lbl = tk.Label(
                table_frame,
                text=str(col_name),
                bg=ui_config.COLOR_PRIMARIO,
                fg=ui_config.COLOR_TEXTO,
                anchor="w",
                padx=6,
                pady=4,
            )
            lbl.grid(row=0, column=col_idx, sticky="nsew")

        title_col = len(columns)
        concept_col = len(columns) + 1

        tk.Label(
            table_frame,
            text="Título",
            bg=ui_config.COLOR_PRIMARIO,
            fg=ui_config.COLOR_TEXTO,
            anchor="w",
            padx=6,
            pady=4,
        ).grid(row=0, column=title_col, sticky="nsew")

        tk.Label(
            table_frame,
            text="Concepto",
            bg=ui_config.COLOR_PRIMARIO,
            fg=ui_config.COLOR_TEXTO,
            anchor="w",
            padx=6,
            pady=4,
        ).grid(row=0, column=concept_col, sticky="nsew")

        # Filas
        for row_offset, (_, row) in enumerate(self._df.iterrows(), start=1):
            for col_idx, col_name in enumerate(columns):
                value = row[col_name]
                text = "" if pd.isna(value) else str(value)
                ttk.Label(table_frame, text=text).grid(
                    row=row_offset, column=col_idx, sticky="nsew", padx=4, pady=2
                )

            title_var = tk.StringVar(value=EMPTY_OPTION)
            concept_var = tk.StringVar(value=EMPTY_OPTION)

            title_combo = ttk.Combobox(
                table_frame,
                textvariable=title_var,
                state="readonly",
                values=[EMPTY_OPTION] + TITLE_OPTIONS,
                width=32,
            )
            title_combo.grid(row=row_offset, column=title_col, sticky="nsew", padx=4, pady=2)

            concept_combo = ttk.Combobox(
                table_frame,
                textvariable=concept_var,
                state="readonly",
                values=[EMPTY_OPTION],
                width=45,
            )
            concept_combo.grid(
                row=row_offset, column=concept_col, sticky="nsew", padx=4, pady=2
            )

            widgets = RowSelectionWidgets(
                title_var=title_var,
                concept_var=concept_var,
                title_combo=title_combo,
                concept_combo=concept_combo,
            )
            self._row_widgets.append(widgets)

            def _make_on_title_change(w: RowSelectionWidgets):
                def _handler(_: object) -> None:
                    title = w.title_var.get().strip()
                    concepts = TITLE_TO_CONCEPTS.get(title, []) if title else []
                    w.concept_combo["values"] = [EMPTY_OPTION] + list(concepts)
                    w.concept_var.set(EMPTY_OPTION)

                return _handler

            title_combo.bind("<<ComboboxSelected>>", _make_on_title_change(widgets))

        # Botones abajo
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=pad, pady=pad)

        ttk.Button(btn_frame, text=ui_config.BTN_CANCEL_TEXT, command=self._on_cancel).pack(
            side=tk.RIGHT
        )
        ttk.Button(
            btn_frame,
            text=ui_config.BTN_ACCEPT_TEXT,
            command=self._on_accept,
            style="Accent.TButton",
        ).pack(side=tk.RIGHT, padx=(0, pad))

    def _on_cancel(self) -> None:
        self.destroy()

    def _on_accept(self) -> None:
        titles: list[Optional[str]] = []
        concepts: list[Optional[str]] = []

        for w in self._row_widgets:
            t = w.title_var.get().strip()
            c = w.concept_var.get().strip()
            titles.append(t if t != EMPTY_OPTION else "")
            concepts.append(c if c != EMPTY_OPTION else "")

        try:
            write_title_concept_to_excel(
                excel_path=self._excel_path,
                sheet_name=self._sheet_name,
                excel_row_numbers=self._excel_row_numbers,
                titles=titles,
                concepts=concepts,
            )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar en Excel: {e}")
            return

        messagebox.showinfo("Listo", "Se guardaron Título y Concepto en columnas E y F.")
        open_file_in_os(self._excel_path)
        self.destroy()
