"""CustomTkinter desktop UI for Measurement Converter (rounded modern controls)."""

from __future__ import annotations

import json
import sys
import tkinter as tk
from pathlib import Path
from typing import Any, Optional

import customtkinter as ctk

from measurement_converter import __app_name__, __version__
from measurement_converter.convert import (
    FRACTION_CHOICES,
    format_mm,
    imperial_to_mm,
    mm_to_imperial,
    parse_float,
)

WINDOW_W = 340
WINDOW_H = 620

# History list: keep many, show about four rows at a time
HISTORY_KEEP = 50
HISTORY_VISIBLE = 4
HISTORY_ROW_H = 34  # button + vertical padding

# Fraction dropdown: CustomTkinter needs a visible blank label
FRAC_BLANK = "—"
FRAC_VALUES = [FRAC_BLANK] + [f for f in FRACTION_CHOICES if f]

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#E2E8F0",
        "card": "#FFFFFF",
        "card_border": "#94A3B8",
        "text": "#0F172A",
        "muted": "#64748B",
        "accent": "#1D6FBF",
        "accent_hover": "#155A9A",
        "chip_bg": "#BFDBFE",
        "chip_hover": "#93C5FD",
        "chip_text": "#1E3A5F",
        "entry_bg": "#EFF6FF",       # light blue fill (matches accent family)
        "entry_border": "#1D6FBF",   # same blue as accent, thin outline
        "border": "#CBD5E1",
        "secondary_btn": "#CBD5E1",
        "secondary_hover": "#94A3B8",
        "history_row": "#F1F5F9",
        "history_hover": "#BFDBFE",
        "scrollbar": "#94A3B8",
        "scrollbar_hover": "#64748B",
    },
    "dark": {
        "bg": "#0F172A",
        "card": "#1E293B",
        "card_border": "#334155",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "accent": "#38BDF8",
        "accent_hover": "#0EA5E9",
        "chip_bg": "#1E3A5F",
        "chip_hover": "#2563EB",
        "chip_text": "#E0F2FE",
        "entry_bg": "#0C4A6E",
        "entry_border": "#38BDF8",   # accent blue outline
        "border": "#334155",
        "secondary_btn": "#334155",
        "secondary_hover": "#475569",
        "history_row": "#0F172A",
        "history_hover": "#1E3A5F",
        "scrollbar": "#475569",
        "scrollbar_hover": "#64748B",
    },
}


def _resource_path(*parts: str) -> Path:
    """Resolve assets next to source or inside a PyInstaller bundle."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)  # type: ignore[attr-defined]
    else:
        base = Path(__file__).resolve().parents[2]
    return base.joinpath(*parts)


def _config_path() -> Path:
    return Path.home() / ".measurement_converter.json"


def _load_mode() -> str:
    try:
        data = json.loads(_config_path().read_text(encoding="utf-8"))
        mode = str(data.get("appearance", "light")).lower()
        if mode in ("light", "dark"):
            return mode
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        pass
    return "light"


def _save_mode(mode: str) -> None:
    try:
        _config_path().write_text(
            json.dumps({"appearance": mode}, indent=2) + "\n",
            encoding="utf-8",
        )
    except OSError:
        pass


class MeasurementConverterApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self._mode = _load_mode()
        self._colors = THEMES[self._mode]
        ctk.set_appearance_mode(self._mode)
        ctk.set_default_color_theme("blue")

        self.title(__app_name__)
        self.minsize(WINDOW_W, 520)
        self.geometry(f"{WINDOW_W}x{WINDOW_H}")
        self.resizable(False, True)

        self._updating = False
        self._history: list[str] = []
        self._history_job: Optional[str] = None
        self._history_rows: list[ctk.CTkButton] = []
        self._chip_buttons: list[ctk.CTkButton] = []
        self._section_labels: list[ctk.CTkLabel] = []
        self._cards: list[ctk.CTkFrame] = []
        self._unit_labels: list[ctk.CTkLabel] = []

        self.mm_var = tk.StringVar(value="")
        self.feet_var = tk.StringVar(value="")
        self.inches_var = tk.StringVar(value="")
        self.fraction_var = tk.StringVar(value=FRAC_BLANK)
        self.result_var = tk.StringVar(value='0 mm  =  0\' 0"')

        self._set_icon()
        self._build()
        self._apply_theme()
        self._center()

        self.mm_var.trace_add("write", self._on_mm_change)
        self.feet_var.trace_add("write", self._on_imperial_change)
        self.inches_var.trace_add("write", self._on_imperial_change)

        self.after(120, lambda: self.mm_entry.focus_set())

    def _c(self, key: str) -> str:
        return self._colors[key]

    def _set_icon(self) -> None:
        icon = _resource_path("assets", "icon.png")
        if icon.is_file():
            try:
                self._icon_img = tk.PhotoImage(file=str(icon))
                self.iconphoto(True, self._icon_img)
            except tk.TclError:
                pass

    def _build(self) -> None:
        c = self._c
        outer = ctk.CTkFrame(self, fg_color="transparent")
        outer.pack(fill="both", expand=True, padx=14, pady=14)
        self._outer = outer

        # Title row + theme toggle
        title_row = ctk.CTkFrame(outer, fg_color="transparent")
        title_row.pack(fill="x")
        self.title_label = ctk.CTkLabel(
            title_row,
            text=__app_name__,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=c("text"),
            anchor="w",
        )
        self.title_label.pack(side="left", fill="x", expand=True)

        self.theme_btn = ctk.CTkButton(
            title_row,
            text=self._theme_btn_label(),
            width=88,
            height=30,
            corner_radius=10,
            font=ctk.CTkFont(size=12),
            command=self._toggle_theme,
        )
        self.theme_btn.pack(side="right")

        self.subtitle_label = ctk.CTkLabel(
            outer,
            text='mm ↔ inches · woodworking & 3D printing · to 1/16"',
            font=ctk.CTkFont(size=11),
            text_color=c("muted"),
            anchor="w",
        )
        self.subtitle_label.pack(fill="x", pady=(0, 10))

        # --- mm card ---
        self.mm_card = ctk.CTkFrame(outer, corner_radius=14, border_width=1)
        self.mm_card.pack(fill="x", pady=(0, 8))
        self._cards.append(self.mm_card)
        mm_inner = ctk.CTkFrame(self.mm_card, fg_color="transparent")
        mm_inner.pack(fill="x", padx=12, pady=12)

        lbl_mm = ctk.CTkLabel(
            mm_inner, text="MILLIMETERS", font=ctk.CTkFont(size=11), anchor="w"
        )
        lbl_mm.pack(fill="x")
        self._section_labels.append(lbl_mm)

        self.mm_entry = ctk.CTkEntry(
            mm_inner,
            textvariable=self.mm_var,
            height=42,
            corner_radius=12,
            border_width=2,
            font=ctk.CTkFont(size=18),
            placeholder_text="0",
        )
        self.mm_entry.pack(fill="x", pady=(6, 0))

        lbl_quick = ctk.CTkLabel(
            mm_inner, text="QUICK MM", font=ctk.CTkFont(size=11), anchor="w"
        )
        lbl_quick.pack(fill="x", pady=(10, 4))
        self._section_labels.append(lbl_quick)

        quick = ctk.CTkFrame(mm_inner, fg_color="transparent")
        quick.pack(fill="x")
        quick_presets = (
            (1, "1"),
            (2, "2"),
            (4, "4"),
            (6, "6"),
            (10, "10"),
            (20, "20"),
            (50, "50"),
        )
        for i, (val, label) in enumerate(quick_presets):
            chip = ctk.CTkButton(
                quick,
                text=label,
                width=0,
                height=30,
                corner_radius=10,
                font=ctk.CTkFont(size=12, weight="bold"),
                border_width=1,
                command=lambda v=float(val): self._set_mm(v),
            )
            chip.grid(row=0, column=i, padx=2, sticky="ew")
            quick.grid_columnconfigure(i, weight=1, uniform="chips")
            self._chip_buttons.append(chip)

        # --- imperial card ---
        self.imp_card = ctk.CTkFrame(outer, corner_radius=14, border_width=1)
        self.imp_card.pack(fill="x", pady=(0, 8))
        self._cards.append(self.imp_card)
        imp_inner = ctk.CTkFrame(self.imp_card, fg_color="transparent")
        imp_inner.pack(fill="x", padx=12, pady=12)

        lbl_imp = ctk.CTkLabel(
            imp_inner, text="IMPERIAL", font=ctk.CTkFont(size=11), anchor="w"
        )
        lbl_imp.pack(fill="x")
        self._section_labels.append(lbl_imp)

        row = ctk.CTkFrame(imp_inner, fg_color="transparent")
        row.pack(fill="x", pady=(6, 0))

        self.feet_entry = ctk.CTkEntry(
            row,
            textvariable=self.feet_var,
            width=52,
            height=36,
            corner_radius=10,
            border_width=2,
            font=ctk.CTkFont(size=14),
            placeholder_text="ft",
        )
        self.feet_entry.pack(side="left")
        ft_lbl = ctk.CTkLabel(row, text="ft", font=ctk.CTkFont(size=11))
        ft_lbl.pack(side="left", padx=(4, 8))
        self._unit_labels.append(ft_lbl)

        self.inches_entry = ctk.CTkEntry(
            row,
            textvariable=self.inches_var,
            width=52,
            height=36,
            corner_radius=10,
            border_width=2,
            font=ctk.CTkFont(size=14),
            placeholder_text="in",
        )
        self.inches_entry.pack(side="left")
        in_lbl = ctk.CTkLabel(row, text="in", font=ctk.CTkFont(size=11))
        in_lbl.pack(side="left", padx=(4, 8))
        self._unit_labels.append(in_lbl)

        self.fraction_combo = ctk.CTkComboBox(
            row,
            values=FRAC_VALUES,
            width=100,
            height=36,
            corner_radius=10,
            border_width=2,
            font=ctk.CTkFont(size=12),
            state="readonly",
            command=self._on_fraction_selected,
        )
        self.fraction_combo.set(FRAC_BLANK)
        self.fraction_combo.pack(side="left")
        frac_lbl = ctk.CTkLabel(row, text='1/16"', font=ctk.CTkFont(size=12))
        frac_lbl.pack(side="left", padx=(8, 0))
        self._unit_labels.append(frac_lbl)

        # --- result card ---
        self.res_card = ctk.CTkFrame(outer, corner_radius=14, border_width=1)
        self.res_card.pack(fill="x", pady=(0, 8))
        self._cards.append(self.res_card)
        res_inner = ctk.CTkFrame(self.res_card, fg_color="transparent")
        res_inner.pack(fill="x", padx=12, pady=12)

        self.result_label = ctk.CTkLabel(
            res_inner,
            textvariable=self.result_var,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        )
        self.result_label.pack(fill="x")

        btn_row = ctk.CTkFrame(res_inner, fg_color="transparent")
        btn_row.pack(fill="x", pady=(10, 0))

        self.clear_btn = ctk.CTkButton(
            btn_row,
            text="Clear",
            width=80,
            height=34,
            corner_radius=10,
            font=ctk.CTkFont(size=12),
            command=self._clear,
        )
        self.clear_btn.pack(side="left")

        self.copy_status = ctk.CTkLabel(
            btn_row,
            text="mm value auto-copies",
            font=ctk.CTkFont(size=11),
        )
        self.copy_status.pack(side="left", padx=(10, 0))

        # --- history (viewport sized for ~4 rows) ---
        self.hist_heading = ctk.CTkLabel(
            outer, text="HISTORY", font=ctk.CTkFont(size=11), anchor="w"
        )
        self.hist_heading.pack(fill="x", pady=(2, 4))
        self._section_labels.append(self.hist_heading)

        self.hist_card = ctk.CTkFrame(outer, corner_radius=14, border_width=1)
        self.hist_card.pack(fill="x")
        self._cards.append(self.hist_card)

        hist_h = HISTORY_VISIBLE * HISTORY_ROW_H + 16
        self.history_scroll = ctk.CTkScrollableFrame(
            self.hist_card,
            fg_color="transparent",
            corner_radius=12,
            height=hist_h,
        )
        self.history_scroll.pack(fill="x", padx=6, pady=6)

        self.footer_label = ctk.CTkLabel(
            outer,
            text=f"v{__version__}  ·  1 in = 25.4 mm  ·  offline standalone",
            font=ctk.CTkFont(size=10),
            anchor="w",
        )
        self.footer_label.pack(fill="x", pady=(8, 0))

        self.bind("<Escape>", lambda e: self._clear())
        self.bind("<Control-l>", lambda e: self._clear())
        self.bind("<Command-l>", lambda e: self._clear())

    def _theme_btn_label(self) -> str:
        return "Dark mode" if self._mode == "light" else "Light mode"

    def _toggle_theme(self) -> None:
        self._mode = "dark" if self._mode == "light" else "light"
        self._colors = THEMES[self._mode]
        ctk.set_appearance_mode(self._mode)
        _save_mode(self._mode)
        self._apply_theme()
        # Rebuild history now, and again after CustomTkinter finishes its own
        # appearance redraw (which can reset child colors a moment later).
        self._render_history()
        self.after_idle(self._render_history)
        self.after(80, self._render_history)

    def _apply_theme(self) -> None:
        c = self._c
        self.configure(fg_color=c("bg"))

        self.title_label.configure(text_color=c("text"))
        self.subtitle_label.configure(text_color=c("muted"))
        self.footer_label.configure(text_color=c("muted"))
        self.hist_heading.configure(text_color=c("muted"))

        self.theme_btn.configure(
            text=self._theme_btn_label(),
            fg_color=c("secondary_btn"),
            hover_color=c("secondary_hover"),
            text_color=c("text"),
        )

        for card in self._cards:
            card.configure(fg_color=c("card"), border_color=c("card_border"))

        for lbl in self._section_labels:
            lbl.configure(text_color=c("muted"))
        for lbl in self._unit_labels:
            lbl.configure(text_color=c("muted"))

        entry_kw: dict[str, Any] = {
            "fg_color": c("entry_bg"),
            "border_color": c("entry_border"),
            "text_color": c("text"),
        }
        self.mm_entry.configure(**entry_kw)
        self.feet_entry.configure(**entry_kw)
        self.inches_entry.configure(**entry_kw)
        self.fraction_combo.configure(
            fg_color=c("entry_bg"),
            border_color=c("entry_border"),
            text_color=c("text"),
            button_color=c("accent"),
            button_hover_color=c("accent_hover"),
            dropdown_fg_color=c("card"),
            dropdown_hover_color=c("chip_bg"),
            dropdown_text_color=c("text"),
        )

        for chip in self._chip_buttons:
            chip.configure(
                fg_color=c("chip_bg"),
                hover_color=c("chip_hover"),
                text_color=c("chip_text"),
                border_color=c("accent"),
            )

        self.result_label.configure(text_color=c("accent"))
        self.clear_btn.configure(
            fg_color=c("secondary_btn"),
            hover_color=c("secondary_hover"),
            text_color=c("text"),
        )
        # History container + scrollbar (rows are rebuilt or recolored separately)
        self.history_scroll.configure(
            fg_color=c("card"),
            scrollbar_button_color=c("scrollbar"),
            scrollbar_button_hover_color=c("scrollbar_hover"),
        )
        self._recolor_history_rows()

        status = self.copy_status.cget("text")
        if not str(status).startswith("Copied"):
            self.copy_status.configure(text_color=c("muted"))

    def _center(self) -> None:
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x = max(0, (sw - WINDOW_W) // 2)
        y = max(0, (sh - WINDOW_H) // 3)
        self.geometry(f"{WINDOW_W}x{WINDOW_H}+{x}+{y}")

    def _fraction_key(self) -> str:
        raw = self.fraction_combo.get() if hasattr(self, "fraction_combo") else self.fraction_var.get()
        if raw in ("", FRAC_BLANK, None):
            return ""
        return str(raw)

    def _set_mm(self, value: float) -> None:
        self.mm_var.set(format_mm(value))

    def _on_fraction_selected(self, _choice: str) -> None:
        self._on_imperial_change()

    def _on_mm_change(self, *_args) -> None:
        if self._updating:
            return
        mm = parse_float(self.mm_var.get())
        if mm is None:
            if not self.mm_var.get().strip():
                self._updating = True
                self.feet_var.set("")
                self.inches_var.set("")
                self.fraction_combo.set(FRAC_BLANK)
                self.result_var.set('0 mm  =  0\' 0"')
                self._updating = False
            return
        imp = mm_to_imperial(mm)
        self._updating = True
        self.feet_var.set(str(imp.feet) if imp.feet else "")
        if imp.inches or imp.fraction:
            self.inches_var.set(str(imp.inches))
        else:
            self.inches_var.set("" if not imp.feet else "0")
        self.fraction_combo.set(imp.fraction if imp.fraction else FRAC_BLANK)
        line = f"{format_mm(mm)} mm  =  {imp.format()}"
        self.result_var.set(line)
        self._updating = False
        self._schedule_history(line)

    def _on_imperial_change(self, *_args) -> None:
        if self._updating:
            return
        feet = parse_float(self.feet_var.get()) or 0.0
        inches = parse_float(self.inches_var.get()) or 0.0
        fraction = self._fraction_key()

        if (
            not self.feet_var.get().strip()
            and not self.inches_var.get().strip()
            and not fraction
        ):
            self._updating = True
            self.mm_var.set("")
            self.result_var.set('0 mm  =  0\' 0"')
            self._updating = False
            return

        if self.feet_var.get().strip() in ("-", ".") or self.inches_var.get().strip() in ("-", "."):
            return

        mm = imperial_to_mm(feet=feet, inches=inches, fraction=fraction)
        self._updating = True
        self.mm_var.set(format_mm(mm))
        imp = mm_to_imperial(mm)
        line = f"{format_mm(mm)} mm  =  {imp.format()}"
        self.result_var.set(line)
        self._updating = False
        self._schedule_history(line)

    def _schedule_history(self, line: str) -> None:
        """Debounce history + clipboard so typing does not flood either."""
        if self._history_job is not None:
            try:
                self.after_cancel(self._history_job)
            except (tk.TclError, ValueError):
                pass
        self._history_job = self.after(450, lambda: self._commit_result(line))

    def _commit_result(self, line: str) -> None:
        self._history_job = None
        if not line or line.startswith("0 mm"):
            return
        mm_text = (self.mm_var.get() or "").strip()
        if mm_text:
            self._auto_copy(mm_text)
        if self._history and self._history[0] == line:
            return
        self._history.insert(0, line)
        self._history = self._history[:HISTORY_KEEP]
        self._render_history()

    def _auto_copy(self, text: str) -> None:
        """Copy just the mm value to the system clipboard."""
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.update_idletasks()
            if hasattr(self, "copy_status"):
                self.copy_status.configure(text=f"Copied {text} mm", text_color=self._c("accent"))
                self.after(900, self._reset_copy_status)
        except tk.TclError:
            pass

    def _reset_copy_status(self) -> None:
        if hasattr(self, "copy_status"):
            self.copy_status.configure(
                text="mm value auto-copies",
                text_color=self._c("muted"),
            )

    def _recolor_history_rows(self) -> None:
        c = self._c
        for row in list(self._history_rows):
            try:
                if row.winfo_exists():
                    row.configure(
                        fg_color=c("history_row"),
                        hover_color=c("history_hover"),
                        text_color=c("text"),
                        bg_color=c("card"),
                    )
            except tk.TclError:
                pass

    def _render_history(self) -> None:
        # Wipe tracked history buttons, then any leftover CTkButtons in the scroller
        for row in list(self._history_rows):
            try:
                row.destroy()
            except tk.TclError:
                pass
        self._history_rows.clear()

        for w in list(self.history_scroll.winfo_children()):
            try:
                if isinstance(w, ctk.CTkButton):
                    w.destroy()
            except tk.TclError:
                pass

        c = self._c
        for item in self._history:
            row = ctk.CTkButton(
                self.history_scroll,
                text=item,
                anchor="w",
                height=30,
                corner_radius=8,
                fg_color=c("history_row"),
                hover_color=c("history_hover"),
                text_color=c("text"),
                bg_color=c("card"),
                font=ctk.CTkFont(size=12),
                command=lambda line=item: self._reuse_line(line),
            )
            row.pack(fill="x", pady=2)
            self._history_rows.append(row)

        # Refresh scroll frame + canvas background for current theme
        self.history_scroll.configure(
            fg_color=c("card"),
            scrollbar_button_color=c("scrollbar"),
            scrollbar_button_hover_color=c("scrollbar_hover"),
        )
        # CTkScrollableFrame is a tk.Frame inside a Canvas — set native bg directly
        try:
            tk.Frame.configure(self.history_scroll, bg=c("card"))
        except (tk.TclError, TypeError, ValueError):
            pass
        parent_canvas = getattr(self.history_scroll, "_parent_canvas", None)
        if parent_canvas is not None:
            try:
                parent_canvas.configure(bg=c("card"))
            except (tk.TclError, TypeError, ValueError):
                pass
        self.update_idletasks()

    def _reuse_line(self, line: str) -> None:
        if " mm" in line:
            self.mm_var.set(line.split(" mm", 1)[0].strip())

    def _clear(self) -> None:
        self._updating = True
        self.mm_var.set("")
        self.feet_var.set("")
        self.inches_var.set("")
        self.fraction_combo.set(FRAC_BLANK)
        self.result_var.set('0 mm  =  0\' 0"')
        self._updating = False
        self.mm_entry.focus_set()


def run() -> None:
    app = MeasurementConverterApp()
    app.mainloop()


if __name__ == "__main__":
    run()
