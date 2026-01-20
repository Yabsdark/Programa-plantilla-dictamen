from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class TooltipStyle:
    bg: str
    fg: str
    padding: tuple[int, int]
    wraplength: int


class Tooltip:
    def __init__(
        self,
        widget: tk.Widget,
        text: str,
        *,
        delay_ms: int = 400,
        style: Optional[TooltipStyle] = None,
    ) -> None:
        self._widget = widget
        self._text = text
        self._delay_ms = delay_ms
        self._style = style

        self._after_id: Optional[str] = None
        self._tip_window: Optional[tk.Toplevel] = None

        widget.bind("<Enter>", self._on_enter, add="+")
        widget.bind("<Leave>", self._on_leave, add="+")
        widget.bind("<ButtonPress>", self._on_leave, add="+")

    def _on_enter(self, event: tk.Event) -> None:
        if not self._text:
            return
        self._schedule(event)

    def _on_leave(self, _: tk.Event) -> None:
        self._cancel()
        self._hide()

    def _schedule(self, event: tk.Event) -> None:
        self._cancel()
        self._after_id = self._widget.after(self._delay_ms, lambda: self._show(event))

    def _cancel(self) -> None:
        if self._after_id is None:
            return
        try:
            self._widget.after_cancel(self._after_id)
        except Exception:
            pass
        self._after_id = None

    def _show(self, event: tk.Event) -> None:
        if self._tip_window is not None:
            return

        tip = tk.Toplevel(self._widget)
        tip.wm_overrideredirect(True)
        try:
            tip.attributes("-topmost", True)
        except Exception:
            pass

        style = self._style or TooltipStyle(
            bg="#003D79",
            fg="#FFFFFF",
            padding=(8, 6),
            wraplength=360,
        )

        label = tk.Label(
            tip,
            text=self._text,
            justify="left",
            background=style.bg,
            foreground=style.fg,
            padx=style.padding[0],
            pady=style.padding[1],
            wraplength=style.wraplength,
            relief="solid",
            borderwidth=1,
        )
        label.pack()

        # Posicionar cerca del mouse, con un pequeño offset.
        x = int(getattr(event, "x_root", 0)) + 12
        y = int(getattr(event, "y_root", 0)) + 12
        tip.wm_geometry(f"+{x}+{y}")

        self._tip_window = tip

    def _hide(self) -> None:
        if self._tip_window is None:
            return
        try:
            self._tip_window.destroy()
        except Exception:
            pass
        self._tip_window = None


def attach_tooltip(
    widget: tk.Widget,
    text: str,
    *,
    delay_ms: int = 400,
    style: Optional[TooltipStyle] = None,
) -> Tooltip:
    tip = Tooltip(widget, text, delay_ms=delay_ms, style=style)
    # Mantén referencia para evitar que el callback se pierda.
    setattr(widget, "_tooltip", tip)
    return tip
