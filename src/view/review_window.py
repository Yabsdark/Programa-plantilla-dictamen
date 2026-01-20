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
from src.view.tooltip import TooltipStyle, attach_tooltip
from src.view.zoom import ZoomConfig, get_zoom_manager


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

        # En Windows, abrir maximizada ayuda mucho a la legibilidad.
        try:
            self.state("zoomed")
        except Exception:
            pass

        self._excel_path = excel_path
        self._sheet_name = sheet_name
        self._df = df
        self._excel_row_numbers = excel_row_numbers

        self._row_widgets: list[RowSelectionWidgets] = []

        self._zoom = get_zoom_manager(
            self,
            config=ZoomConfig(
                step=ui_config.ZOOM_STEP,
                min_factor=ui_config.ZOOM_MIN,
                max_factor=ui_config.ZOOM_MAX,
            ),
        )
        self._zoom.install(self)

        self._zoom_label_var = tk.StringVar(value="Zoom: 100%")
        self._zoom.add_listener(self._on_zoom_change)

        self._build_ui()

        # Modal sin forzar estilo de diálogo (en Windows `transient` puede ocultar minimizar/maximizar)
        self.grab_set()

    def _build_ui(self) -> None:
        pad = ui_config.PADDING

        tooltip_style = TooltipStyle(
            bg=ui_config.COLOR_PRIMARIO,
            fg=ui_config.COLOR_TEXTO,
            padding=(10, 8),
            wraplength=ui_config.TOOLTIP_WRAPLEN,
        )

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

            # Si el contenido es más ancho que el canvas, deja que crezca para habilitar scroll horizontal.
            try:
                desired_width = max(canvas.winfo_width(), table_frame.winfo_reqwidth())
                canvas.itemconfig(window_id, width=desired_width)
            except Exception:
                pass

        def _on_canvas_configure(_: object) -> None:
            # Ajusta al menos al ancho del canvas, pero sin bloquear el scroll horizontal.
            try:
                desired_width = max(canvas.winfo_width(), table_frame.winfo_reqwidth())
                canvas.itemconfig(window_id, width=desired_width)
            except Exception:
                pass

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

        zoom_out_btn = ttk.Button(
            btn_frame,
            text=ui_config.BTN_ZOOM_OUT_TEXT,
            command=lambda: self._zoom.adjust(-ui_config.ZOOM_STEP),
            width=3,
        )
        zoom_out_btn.pack(side=tk.LEFT)

        attach_tooltip(
            zoom_out_btn,
            ui_config.TOOLTIPS.get("btn_zoom_out", ""),
            delay_ms=ui_config.TOOLTIP_DELAY_MS,
            style=tooltip_style,
        )

        reset_zoom_btn = ttk.Button(
            btn_frame,
            text=ui_config.BTN_RESET_ZOOM_TEXT,
            command=self._zoom.reset,
        )
        reset_zoom_btn.pack(side=tk.LEFT, padx=(pad, 0))

        attach_tooltip(
            reset_zoom_btn,
            ui_config.TOOLTIPS.get("btn_reset_zoom", ""),
            delay_ms=ui_config.TOOLTIP_DELAY_MS,
            style=tooltip_style,
        )

        ttk.Label(btn_frame, textvariable=self._zoom_label_var).pack(side=tk.LEFT, padx=(pad, 0))

        zoom_in_btn = ttk.Button(
            btn_frame,
            text=ui_config.BTN_ZOOM_IN_TEXT,
            command=lambda: self._zoom.adjust(ui_config.ZOOM_STEP),
            width=3,
        )
        zoom_in_btn.pack(side=tk.LEFT, padx=(pad, 0))

        attach_tooltip(
            zoom_in_btn,
            ui_config.TOOLTIPS.get("btn_zoom_in", ""),
            delay_ms=ui_config.TOOLTIP_DELAY_MS,
            style=tooltip_style,
        )

        cancel_btn = ttk.Button(btn_frame, text=ui_config.BTN_CANCEL_TEXT, command=self._on_cancel)
        cancel_btn.pack(side=tk.RIGHT)

        attach_tooltip(
            cancel_btn,
            ui_config.TOOLTIPS.get("btn_cancel", ""),
            delay_ms=ui_config.TOOLTIP_DELAY_MS,
            style=tooltip_style,
        )

        accept_btn = ttk.Button(
            btn_frame,
            text=ui_config.BTN_ACCEPT_TEXT,
            command=self._on_accept,
            style="Accent.TButton",
        )
        accept_btn.pack(side=tk.RIGHT, padx=(0, pad))

        attach_tooltip(
            accept_btn,
            ui_config.TOOLTIPS.get("btn_accept", ""),
            delay_ms=ui_config.TOOLTIP_DELAY_MS,
            style=tooltip_style,
        )

    def _on_zoom_change(self, factor: float) -> None:
        self._zoom_label_var.set(f"Zoom: {int(round(factor * 100))}%")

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
