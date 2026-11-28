from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk


BACKGROUND = "#eef2f9"
SURFACE = "#ffffff"
SURFACE_ALT = "#f8fafc"
TEXT = "#0f172a"
TEXT_MUTED = "#64748b"
BORDER = "#dbe3ef"
PRIMARY = "#2563eb"
PRIMARY_DARK = "#1d4ed8"
PRIMARY_LIGHT = "#dbeafe"
NAVY = "#0f172a"
SUCCESS = "#15803d"
SUCCESS_LIGHT = "#dcfce7"
WARNING = "#b45309"
WARNING_LIGHT = "#fef3c7"
DANGER = "#b91c1c"
DANGER_LIGHT = "#fee2e2"

FONT_FAMILY = "Segoe UI"

_STATUS_BAR = "#e2e8f0"


def _pick_font_family(root: tk.Misc) -> str:
    available = set(tkfont.families(root))
    for candidate in (
        "Segoe UI",
        "Inter",
        "Ubuntu",
        "Noto Sans",
        "DejaVu Sans",
        "Liberation Sans",
        "Helvetica",
    ):
        if candidate in available:
            return candidate
    return "TkDefaultFont"


def apply_theme(root: tk.Misc, style: ttk.Style) -> None:
    global FONT_FAMILY
    FONT_FAMILY = _pick_font_family(root)

    root.configure(bg=BACKGROUND)
    root.option_add("*TCombobox*Listbox.background", SURFACE)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", PRIMARY)
    root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

    style.configure(".", font=(FONT_FAMILY, 10), background=BACKGROUND, foreground=TEXT)

    # ---------------------------------------------------------------
    # Frames and surfaces
    # ---------------------------------------------------------------
    style.configure("TFrame", background=BACKGROUND)
    style.configure(
        "Card.TFrame",
        background=SURFACE,
        relief="solid",
        borderwidth=1,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
    )
    style.configure(
        "StatCard.TFrame",
        background=SURFACE,
        relief="solid",
        borderwidth=1,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
    )
    style.configure(
        "CardInner.TFrame",
        background=SURFACE,
        borderwidth=0,
        relief="flat",
    )
    style.configure("Accent.TFrame", background=PRIMARY, borderwidth=0)
    style.configure("Divider.TFrame", background=BORDER, borderwidth=0)

    # ---------------------------------------------------------------
    # Labels
    # ---------------------------------------------------------------
    style.configure("TLabel", background=BACKGROUND, foreground=TEXT)
    style.configure(
        "Hero.TLabel",
        background=BACKGROUND,
        foreground=TEXT,
        font=(FONT_FAMILY, 24, "bold"),
    )
    style.configure(
        "Title.TLabel",
        background=BACKGROUND,
        foreground=TEXT,
        font=(FONT_FAMILY, 20, "bold"),
    )
    style.configure(
        "SectionTitle.TLabel",
        background=BACKGROUND,
        foreground=TEXT,
        font=(FONT_FAMILY, 13, "bold"),
    )
    style.configure(
        "Subtitle.TLabel",
        background=BACKGROUND,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 11),
    )
    style.configure(
        "Muted.TLabel",
        background=BACKGROUND,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 10),
    )
    style.configure(
        "CardTitle.TLabel",
        background=SURFACE,
        foreground=TEXT,
        font=(FONT_FAMILY, 16, "bold"),
    )
    style.configure(
        "CardText.TLabel",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 10),
    )
    style.configure(
        "Field.TLabel",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 9, "bold"),
    )
    style.configure(
        "AuthTitle.TLabel",
        background=SURFACE,
        foreground=TEXT,
        font=(FONT_FAMILY, 22, "bold"),
    )
    style.configure(
        "AuthSubtitle.TLabel",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 10),
    )
    style.configure(
        "Hint.TLabel",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 9),
    )
    style.configure(
        "Error.TLabel",
        background=SURFACE,
        foreground=DANGER,
        font=(FONT_FAMILY, 9),
    )
    style.configure(
        "EmptyTitle.TLabel",
        background=SURFACE,
        foreground=TEXT,
        font=(FONT_FAMILY, 14, "bold"),
    )
    style.configure(
        "EmptyHint.TLabel",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 10),
    )
    style.configure(
        "StatValue.TLabel",
        background=SURFACE,
        foreground=TEXT,
        font=(FONT_FAMILY, 22, "bold"),
    )
    style.configure(
        "StatLabel.TLabel",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 9, "bold"),
    )
    style.configure(
        "FareValue.TLabel",
        background=SURFACE,
        foreground=PRIMARY_DARK,
        font=(FONT_FAMILY, 28, "bold"),
    )
    style.configure(
        "FareRow.TLabel",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 9),
    )
    style.configure(
        "FareAmount.TLabel",
        background=SURFACE,
        foreground=TEXT,
        font=(FONT_FAMILY, 9, "bold"),
    )
    style.configure(
        "FareTotal.TLabel",
        background=SURFACE,
        foreground=TEXT,
        font=(FONT_FAMILY, 11, "bold"),
    )

    # ---------------------------------------------------------------
    # Inputs
    # ---------------------------------------------------------------
    style.configure(
        "TEntry",
        fieldbackground=SURFACE,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=(8, 7),
    )
    style.map(
        "TEntry",
        bordercolor=[("focus", PRIMARY), ("!focus", BORDER)],
        lightcolor=[("focus", PRIMARY), ("!focus", BORDER)],
        darkcolor=[("focus", PRIMARY), ("!focus", BORDER)],
    )

    style.configure(
        "TCombobox",
        fieldbackground=SURFACE,
        background=SURFACE,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=(8, 6),
        arrowsize=14,
    )
    style.map(
        "TCombobox",
        bordercolor=[("focus", PRIMARY), ("!focus", BORDER)],
        lightcolor=[("focus", PRIMARY), ("!focus", BORDER)],
        darkcolor=[("focus", PRIMARY), ("!focus", BORDER)],
        fieldbackground=[("readonly", SURFACE)],
    )

    style.configure(
        "Card.TCheckbutton",
        background=SURFACE,
        foreground=TEXT_MUTED,
        font=(FONT_FAMILY, 9),
    )
    style.map(
        "Card.TCheckbutton",
        background=[("active", SURFACE)],
        foreground=[("active", TEXT)],
    )

    # ---------------------------------------------------------------
    # Buttons
    # ---------------------------------------------------------------
    style.configure(
        "TButton",
        padding=(14, 9),
        borderwidth=1,
        focusthickness=1,
        focuscolor=PRIMARY_LIGHT,
        font=(FONT_FAMILY, 10),
    )
    style.configure(
        "Primary.TButton",
        foreground="#ffffff",
        background=PRIMARY,
        bordercolor=PRIMARY,
        lightcolor=PRIMARY,
        darkcolor=PRIMARY_DARK,
        font=(FONT_FAMILY, 10, "bold"),
    )
    style.map(
        "Primary.TButton",
        foreground=[("disabled", "#f8fafc"), ("!disabled", "#ffffff")],
        background=[
            ("disabled", "#94a3b8"),
            ("pressed", PRIMARY_DARK),
            ("active", PRIMARY_DARK),
            ("!disabled", PRIMARY),
        ],
        bordercolor=[("disabled", "#94a3b8"), ("!disabled", PRIMARY)],
        lightcolor=[("disabled", "#94a3b8"), ("!disabled", PRIMARY)],
        darkcolor=[("disabled", "#64748b"), ("!disabled", PRIMARY_DARK)],
    )

    style.configure(
        "Secondary.TButton",
        foreground=PRIMARY,
        background=SURFACE,
        bordercolor="#c7d7f5",
        lightcolor="#dbe7fb",
        darkcolor="#b7cdf3",
    )
    style.map(
        "Secondary.TButton",
        background=[("pressed", "#dbeafe"), ("active", "#eff6ff"), ("!disabled", SURFACE)],
        foreground=[("disabled", "#94a3b8"), ("!disabled", PRIMARY)],
        bordercolor=[("disabled", BORDER), ("!disabled", "#c7d7f5")],
    )

    style.configure(
        "Danger.TButton",
        foreground="#ffffff",
        background=DANGER,
        bordercolor=DANGER,
        lightcolor=DANGER,
        darkcolor="#991b1b",
        font=(FONT_FAMILY, 10, "bold"),
    )
    style.map(
        "Danger.TButton",
        foreground=[("disabled", "#f8fafc"), ("!disabled", "#ffffff")],
        background=[
            ("disabled", "#fca5a5"),
            ("pressed", "#991b1b"),
            ("active", "#991b1b"),
            ("!disabled", DANGER),
        ],
        bordercolor=[("disabled", "#fca5a5"), ("!disabled", DANGER)],
        lightcolor=[("disabled", "#fca5a5"), ("!disabled", DANGER)],
        darkcolor=[("disabled", "#7f1d1d"), ("!disabled", "#991b1b")],
    )

    # ---------------------------------------------------------------
    # Tables and scrollbars
    # ---------------------------------------------------------------
    style.configure(
        "Treeview",
        background=SURFACE,
        fieldbackground=SURFACE,
        foreground=TEXT,
        bordercolor=BORDER,
        borderwidth=1,
        rowheight=32,
        font=(FONT_FAMILY, 10),
    )
    style.configure(
        "Treeview.Heading",
        background="#e8eef8",
        foreground=TEXT,
        bordercolor=BORDER,
        relief="flat",
        font=(FONT_FAMILY, 10, "bold"),
        padding=(8, 8),
    )
    style.map("Treeview", background=[("selected", "#bfdbfe")], foreground=[("selected", TEXT)])
    style.map("Treeview.Heading", background=[("active", "#dce6f5")])

    style.configure(
        "TScrollbar",
        background="#cbd5e1",
        troughcolor="#eef2f9",
        bordercolor="#eef2f9",
        arrowcolor="#475569",
        relief="flat",
    )
    style.map("TScrollbar", background=[("active", "#94a3b8")])

    # ---------------------------------------------------------------
    # Labelframes (kept for compatibility with older views)
    # ---------------------------------------------------------------
    style.configure(
        "TLabelframe",
        background=BACKGROUND,
        borderwidth=1,
        relief="solid",
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
    )
    style.configure(
        "TLabelframe.Label",
        background=BACKGROUND,
        foreground=TEXT,
        font=(FONT_FAMILY, 10, "bold"),
    )
    style.configure(
        "Panel.TLabelframe",
        background=SURFACE,
        borderwidth=1,
        relief="solid",
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
    )
    style.configure(
        "Panel.TLabelframe.Label",
        background=BACKGROUND,
        foreground=TEXT,
        font=(FONT_FAMILY, 10, "bold"),
    )


STATUS_BAR_BG = _STATUS_BAR
