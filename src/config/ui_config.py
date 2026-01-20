"""Configuración visual (Tkinter/ttk).

Centraliza la paleta y roles semánticos para mantener consistencia en toda la UI.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


APP_TITLE = "Clasificación de Excel (Título/Concepto)"

# Ventanas
MAIN_WINDOW_SIZE = "760x230"
REVIEW_WINDOW_SIZE = "1200x700"

# Paleta solicitada (incluye tonos para "sombras"/hover)
COLOR_AZUL_900 = "#002C5F"
COLOR_AZUL_800 = "#003D79"
COLOR_AZUL_700 = "#00529B"

COLOR_AMARILLO_900 = "#E6A600"
COLOR_AMARILLO_800 = "#FDB913"
COLOR_AMARILLO_700 = "#FFCB05"

COLOR_SOMBRA_800 = "#8A5E00"
COLOR_SOMBRA_900 = "#332200"

COLOR_BLANCO = "#FFFFFF"

# Roles semánticos usados por la UI
COLOR_FONDO = COLOR_AZUL_900
COLOR_PRIMARIO = COLOR_AZUL_800
COLOR_PRIMARIO_HOVER = COLOR_AZUL_700
COLOR_ACENTO = COLOR_AMARILLO_800
COLOR_ACENTO_HOVER = COLOR_AMARILLO_700
COLOR_ACENTO_PRESSED = COLOR_AMARILLO_900

# El blanco es el texto (según tu indicación)
COLOR_TEXTO = COLOR_BLANCO

# Campos de entrada (para que se lean bien en fondo oscuro)
COLOR_CAMPO_FONDO = COLOR_AZUL_700
COLOR_CAMPO_TEXTO = COLOR_TEXTO

# Estado desactivado
COLOR_CAMPO_FONDO_DISABLED = COLOR_SOMBRA_900
COLOR_CAMPO_TEXTO_DISABLED = COLOR_TEXTO

COLOR_BOTON_FONDO_DISABLED = COLOR_SOMBRA_800
COLOR_BOTON_TEXTO_DISABLED = COLOR_TEXTO

# Aliases por compatibilidad con el código existente
COLOR_BG = COLOR_FONDO
COLOR_FG = COLOR_TEXTO
COLOR_HEADER_BG = COLOR_PRIMARIO
COLOR_HEADER_FG = COLOR_TEXTO


def apply_theme(root: tk.Misc) -> ttk.Style:
	"""Aplica un tema ttk consistente.

	En Windows, los temas nativos pueden ignorar colores; por eso forzamos "clam"
	cuando está disponible.
	"""

	style = ttk.Style(root)
	try:
		style.theme_use("clam")
	except tk.TclError:
		# Si "clam" no existe en el entorno, dejamos el tema actual.
		pass

	style.configure("TFrame", background=COLOR_FONDO)
	style.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO)

	# Botones
	style.configure(
		"TButton",
		background=COLOR_PRIMARIO,
		foreground=COLOR_TEXTO,
		padding=(10, 6),
	)
	style.map(
		"TButton",
		background=[
			("active", COLOR_PRIMARIO_HOVER),
			("disabled", COLOR_BOTON_FONDO_DISABLED),
		],
		foreground=[("disabled", COLOR_BOTON_TEXTO_DISABLED)],
	)

	style.configure(
		"Accent.TButton",
		background=COLOR_ACENTO,
		foreground=COLOR_TEXTO,
		padding=(10, 6),
	)
	style.map(
		"Accent.TButton",
		background=[
			("active", COLOR_ACENTO_HOVER),
			("pressed", COLOR_ACENTO_PRESSED),
			("disabled", COLOR_BOTON_FONDO_DISABLED),
		],
		foreground=[("disabled", COLOR_BOTON_TEXTO_DISABLED)],
	)

	# Entradas
	style.configure(
		"TEntry",
		fieldbackground=COLOR_CAMPO_FONDO,
		foreground=COLOR_CAMPO_TEXTO,
		insertcolor=COLOR_CAMPO_TEXTO,
	)
	style.map(
		"TEntry",
		fieldbackground=[("disabled", COLOR_CAMPO_FONDO_DISABLED)],
		foreground=[("disabled", COLOR_CAMPO_TEXTO_DISABLED)],
	)

	# Combobox
	style.configure(
		"TCombobox",
		fieldbackground=COLOR_CAMPO_FONDO,
		foreground=COLOR_CAMPO_TEXTO,
	)
	style.map(
		"TCombobox",
		fieldbackground=[
			("readonly", COLOR_CAMPO_FONDO),
			("disabled", COLOR_CAMPO_FONDO_DISABLED),
		],
		foreground=[("disabled", COLOR_CAMPO_TEXTO_DISABLED)],
	)

	return style


# Espaciado
PADDING = 10

# Textos
BTN_BROWSE_TEXT = "Buscar..."
BTN_RUN_TEXT = "Ejecutar"
BTN_ACCEPT_TEXT = "Aceptar"
BTN_CANCEL_TEXT = "Cancelar"

# Zoom (Ctrl + scroll)
BTN_RESET_ZOOM_TEXT = "Zoom 100%"
BTN_ZOOM_IN_TEXT = "+"
BTN_ZOOM_OUT_TEXT = "-"
ZOOM_STEP = 0.10
ZOOM_MIN = 0.80
ZOOM_MAX = 1.60

# Tooltips
TOOLTIP_DELAY_MS = 450
TOOLTIP_WRAPLEN = 420

# Textos de tooltips (edítalos aquí)
TOOLTIPS: dict[str, str] = {
	"btn_browse": "Busca un archivo Excel en tu equipo.",
	"btn_load_sheets": "Lee el Excel y carga la lista de hojas disponibles.",
	"btn_run": "Abre la ventana de revisión con el rango de filas indicado.",
	"btn_reset_zoom": "Restablece el zoom al 100%.",
	"btn_zoom_in": "Aumenta el zoom (también: Ctrl + rueda).",
	"btn_zoom_out": "Disminuye el zoom (también: Ctrl + rueda).",
	"btn_accept": "Guarda Título y Concepto en el Excel y cierra.",
	"btn_cancel": "Cierra sin guardar cambios.",
}
