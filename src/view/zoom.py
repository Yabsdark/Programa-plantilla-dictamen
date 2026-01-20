from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class ZoomConfig:
    step: float = 0.1
    min_factor: float = 0.8
    max_factor: float = 1.6


_MANAGERS: Dict[int, "ZoomManager"] = {}


class ZoomManager:
    """Zoom global para Tk (Ctrl + rueda).

    Implementado con `tk scaling`, que afecta a toda la app (todas las ventanas).
    """

    def __init__(self, widget: tk.Misc, config: Optional[ZoomConfig] = None) -> None:
        self._tk = widget.tk
        self._config = config or ZoomConfig()

        self._base_scaling = float(self._tk.call("tk", "scaling"))
        self._factor = 1.0
        self._ctrl_down = False
        self._listeners: list[callable[[float], None]] = []

        # Guardamos tamaños base de fuentes globales para escalar de forma visible.
        self._base_font_sizes: dict[str, int] = {}
        for name in (
            "TkDefaultFont",
            "TkTextFont",
            "TkFixedFont",
            "TkMenuFont",
            "TkHeadingFont",
            "TkCaptionFont",
            "TkSmallCaptionFont",
            "TkIconFont",
            "TkTooltipFont",
        ):
            try:
                f = tkfont.nametofont(name)
                size = int(f.cget("size"))
                self._base_font_sizes[name] = size
            except Exception:
                continue

    @property
    def factor(self) -> float:
        return self._factor

    def install(self, widget: tk.Misc) -> None:
        # Bind global para que funcione en todos los widgets/ventanas.
        # En Windows, a veces algunos widgets no disparan el patrón con modificador;
        # por eso también escuchamos <MouseWheel> y verificamos el estado de Ctrl.
        widget.bind_all("<MouseWheel>", self._on_any_wheel, add="+")
        widget.bind_all("<Control-MouseWheel>", self._on_any_wheel, add="+")

        widget.bind_all("<KeyPress-Control_L>", self._on_ctrl_down, add="+")
        widget.bind_all("<KeyPress-Control_R>", self._on_ctrl_down, add="+")
        widget.bind_all("<KeyRelease-Control_L>", self._on_ctrl_up, add="+")
        widget.bind_all("<KeyRelease-Control_R>", self._on_ctrl_up, add="+")

        # Compatibilidad X11 (Linux): rueda como Button-4/5
        widget.bind_all("<Control-Button-4>", self._on_button4, add="+")
        widget.bind_all("<Control-Button-5>", self._on_button5, add="+")

    def _ctrl_pressed(self, event: tk.Event) -> bool:
        if self._ctrl_down:
            return True
        # Fallback: ControlMask suele ser 0x0004.
        return bool(int(getattr(event, "state", 0)) & 0x0004)

    def _on_ctrl_down(self, _: tk.Event) -> None:
        self._ctrl_down = True

    def _on_ctrl_up(self, _: tk.Event) -> None:
        self._ctrl_down = False

    def add_listener(self, callback: callable[[float], None]) -> None:
        self._listeners.append(callback)

    def _on_any_wheel(self, event: tk.Event) -> str | None:
        if not self._ctrl_pressed(event):
            return None

        delta = int(getattr(event, "delta", 0))
        if delta == 0:
            return "break"

        # Windows: delta suele ser +/-120 por notch.
        direction = 1 if delta > 0 else -1
        self.adjust(direction * self._config.step)

        # Evita que el scroll normal ocurra mientras se hace zoom.
        return "break"

    def _on_button4(self, _: tk.Event) -> str:
        self.adjust(self._config.step)
        return "break"

    def _on_button5(self, _: tk.Event) -> str:
        self.adjust(-self._config.step)
        return "break"

    def adjust(self, delta_factor: float) -> None:
        new_factor = self._factor + delta_factor
        new_factor = max(self._config.min_factor, min(self._config.max_factor, new_factor))
        self.set_factor(new_factor)

    def set_factor(self, factor: float) -> None:
        factor = max(self._config.min_factor, min(self._config.max_factor, factor))
        self._factor = factor
        self._apply()

    def reset(self) -> None:
        self._factor = 1.0
        self._apply()

    def _apply(self) -> None:
        self._tk.call("tk", "scaling", self._base_scaling * self._factor)

        # Escala de fuentes: hace que el zoom se note en texto/controles.
        for name, base_size in self._base_font_sizes.items():
            try:
                f = tkfont.nametofont(name)
                sign = -1 if base_size < 0 else 1
                new_size = max(1, int(round(abs(base_size) * self._factor)))
                f.configure(size=sign * new_size)
            except Exception:
                continue

        for cb in list(self._listeners):
            try:
                cb(self._factor)
            except Exception:
                # No rompemos la UI si un listener falla.
                pass


def get_zoom_manager(widget: tk.Misc, config: Optional[ZoomConfig] = None) -> ZoomManager:
    key = id(widget.tk)
    mgr = _MANAGERS.get(key)
    if mgr is None:
        mgr = ZoomManager(widget, config=config)
        _MANAGERS[key] = mgr
    return mgr
