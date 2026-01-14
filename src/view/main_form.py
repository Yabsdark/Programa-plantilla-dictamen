from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from src.config import ui_config
from src.config.excel_config import DEFAULT_END_ROW, DEFAULT_START_ROW
from src.controller.excel_controller import (
    ExcelRangeSelection,
    ensure_writable_excel_path,
    is_excel_file,
    list_sheets,
    read_range_as_dataframe,
)
from src.view.review_window import ReviewWindow


class MainForm(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        ui_config.apply_theme(self)

        self.title(ui_config.APP_TITLE)
        self.geometry(ui_config.MAIN_WINDOW_SIZE)
        self.configure(bg=ui_config.COLOR_BG)

        self._excel_path_var = tk.StringVar(value="")
        self._sheet_var = tk.StringVar(value="")
        self._start_row_var = tk.StringVar(value=str(DEFAULT_START_ROW))
        self._end_row_var = tk.StringVar(value=str(DEFAULT_END_ROW))

        self._build_ui()

    def _build_ui(self) -> None:
        pad = ui_config.PADDING

        container = ttk.Frame(self, padding=pad)
        container.pack(fill=tk.BOTH, expand=True)

        # Ruta
        ttk.Label(container, text="Ruta del Excel:").grid(row=0, column=0, sticky="w")
        path_entry = ttk.Entry(container, textvariable=self._excel_path_var, width=80)
        path_entry.grid(row=1, column=0, sticky="we", padx=(0, pad))
        ttk.Button(
            container,
            text=ui_config.BTN_BROWSE_TEXT,
            command=self._on_browse,
            style="TButton",
        ).grid(row=1, column=1, sticky="e")

        # Hojas
        ttk.Label(container, text="Hoja:").grid(row=2, column=0, sticky="w", pady=(pad, 0))
        self._sheet_combo = ttk.Combobox(container, textvariable=self._sheet_var, state="readonly")
        self._sheet_combo.grid(row=3, column=0, sticky="we", padx=(0, pad))
        ttk.Button(
            container,
            text="Cargar hojas",
            command=self._on_load_sheets,
            style="TButton",
        ).grid(row=3, column=1, sticky="e")

        # Filas
        rows_frame = ttk.Frame(container)
        rows_frame.grid(row=4, column=0, columnspan=2, sticky="w", pady=(pad, 0))

        ttk.Label(rows_frame, text="Filas (de / a):").grid(row=0, column=0, sticky="w")
        ttk.Entry(rows_frame, textvariable=self._start_row_var, width=10).grid(
            row=0, column=1, padx=(pad, 0)
        )
        ttk.Entry(rows_frame, textvariable=self._end_row_var, width=10).grid(
            row=0, column=2, padx=(pad, 0)
        )

        # Ejecutar
        ttk.Button(
            container,
            text=ui_config.BTN_RUN_TEXT,
            command=self._on_run,
            style="Accent.TButton",
        ).grid(row=5, column=0, columnspan=2, sticky="e", pady=(pad, 0))

        container.columnconfigure(0, weight=1)

    def _on_browse(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Selecciona el Excel",
            filetypes=[
                ("Excel", "*.xlsx *.xlsm *.xls"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if not file_path:
            return
        self._excel_path_var.set(file_path)
        self._on_load_sheets()

    def _get_validated_inputs(self) -> tuple[Path, str, int, int] | None:
        raw_path = self._excel_path_var.get().strip().strip('"')
        if not raw_path:
            messagebox.showerror("Error", "Selecciona una ruta de Excel")
            return None

        if not is_excel_file(raw_path):
            messagebox.showerror("Error", "La ruta no es un archivo Excel válido")
            return None

        sheet = self._sheet_var.get().strip()
        if not sheet:
            messagebox.showerror("Error", "Selecciona una hoja")
            return None

        try:
            start_row = int(self._start_row_var.get())
            end_row = int(self._end_row_var.get())
        except ValueError:
            messagebox.showerror("Error", "Las filas deben ser números enteros")
            return None

        if start_row < 2:
            messagebox.showerror("Error", "La fila inicial debe ser 2 o mayor")
            return None
        if end_row < start_row:
            messagebox.showerror("Error", "La fila final debe ser >= fila inicial")
            return None

        return Path(raw_path), sheet, start_row, end_row

    def _on_load_sheets(self) -> None:
        raw_path = self._excel_path_var.get().strip().strip('"')
        if not raw_path or not Path(raw_path).exists():
            return

        try:
            sheets = list_sheets(raw_path)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer el Excel: {e}")
            return

        self._sheet_combo["values"] = sheets
        if sheets:
            self._sheet_var.set(sheets[0])

    def _on_run(self) -> None:
        validated = self._get_validated_inputs()
        if validated is None:
            return

        original_path, sheet, start_row, end_row = validated

        try:
            work_path = ensure_writable_excel_path(original_path)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo preparar el archivo: {e}")
            return

        if work_path != original_path:
            messagebox.showinfo(
                "Copia creada",
                f"El archivo parece estar abierto. Se trabajará sobre una copia:\n{work_path}",
            )

        try:
            selection = ExcelRangeSelection(sheet_name=sheet, start_row=start_row, end_row=end_row)
            df, excel_rows = read_range_as_dataframe(work_path, selection)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer el rango: {e}")
            return

        if df.empty:
            messagebox.showinfo("Sin datos", "No se encontraron filas en ese rango")
            return

        ReviewWindow(
            parent=self,
            excel_path=work_path,
            sheet_name=sheet,
            df=df,
            excel_row_numbers=excel_rows,
        )


def run_app() -> None:
    app = MainForm()
    app.mainloop()
