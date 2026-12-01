from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Sequence


STATUS_COLORS = {
    "pending": ("#fef3c7", "#92400e"),
    "confirmed": ("#dbeafe", "#1e40af"),
    "completed": ("#dcfce7", "#166534"),
    "cancelled": ("#fee2e2", "#991b1b"),
}

SELECTED_STATUS_COLORS = {
    "pending": ("#fcd34d", "#78350f"),
    "confirmed": ("#93c5fd", "#1e3a8a"),
    "completed": ("#86efac", "#14532d"),
    "cancelled": ("#fca5a5", "#7f1d1d"),
}


def status_text(status: str) -> str:
    return status.replace("_", " ").title()


def stat_card(
    parent,
    column: int,
    label: str,
    accent: str,
    value: str = "0",
) -> ttk.Label:
    card = ttk.Frame(parent, style="Card.TFrame", padding=(18, 12))
    card.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=(0, 10) if column < 2 else 0,
    )
    tk.Frame(card, bg=accent, height=3).pack(fill="x", pady=(0, 8))
    value_label = ttk.Label(card, text=value, style="StatValue.TLabel")
    value_label.pack(anchor="w")
    ttk.Label(card, text=label, style="StatLabel.TLabel").pack(anchor="w", pady=(2, 0))
    return value_label


class PasswordEntry(ttk.Frame):
    """Entry with a Show/Hide toggle, using only standard ttk widgets."""

    def __init__(self, parent, width: int = 30, style: str = "CardInner.TFrame"):
        super().__init__(parent, style=style)
        self.columnconfigure(0, weight=1)

        self.entry = ttk.Entry(self, width=width, show="*")
        self.entry.grid(row=0, column=0, sticky="ew")

        self._show = tk.BooleanVar(value=False)
        self.toggle = ttk.Checkbutton(
            self,
            text="Show",
            variable=self._show,
            command=self._toggle,
            style="Card.TCheckbutton",
        )
        self.toggle.grid(row=0, column=1, padx=(8, 0))

    def _toggle(self) -> None:
        self.entry.configure(show="" if self._show.get() else "*")

    def get(self) -> str:
        return self.entry.get()

    def focus_set(self) -> None:  # type: ignore[override]
        self.entry.focus_set()

    def bind_return(self, callback: Callable[[], None]) -> None:
        self.entry.bind("<Return>", lambda _event: callback())


class DataTable(ttk.Frame):
    """Card-styled Treeview with scrollbars and an empty-state overlay."""

    def __init__(
        self,
        parent,
        columns: Sequence[tuple[str, str, int]],
        height: int = 16,
        on_double_click: Callable[[], None] | None = None,
    ):
        super().__init__(parent, style="Card.TFrame", padding=8)

        self.tree = ttk.Treeview(
            self,
            columns=tuple(key for key, _, _ in columns),
            show="tree headings",
            height=height,
            selectmode="browse",
        )
        self.tree.column("#0", width=28, minwidth=28, stretch=False, anchor="center")
        self.tree.heading("#0", text="")
        y_scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        for key, heading, width in columns:
            self.tree.heading(key, text=heading)
            self.tree.column(key, width=width, minwidth=45, anchor="center")

        for status, (background, foreground) in STATUS_COLORS.items():
            self.tree.tag_configure(status, background=background, foreground=foreground)
        for status, (background, foreground) in SELECTED_STATUS_COLORS.items():
            self.tree.tag_configure(
                f"selected_{status}",
                background=background,
                foreground=foreground,
            )

        self._status_by_item: dict[str, str] = {}
        self.tree.bind("<<TreeviewSelect>>", self._refresh_selection_tags, add="+")

        self._on_double_click = on_double_click
        if on_double_click is not None:
            self.tree.bind("<Double-1>", self._handle_double_click)

        self.empty_frame = ttk.Frame(self, style="CardInner.TFrame")
        self.empty_title = ttk.Label(
            self.empty_frame,
            text="No records found",
            style="EmptyTitle.TLabel",
            anchor="center",
        )
        self.empty_title.pack()
        self.empty_hint = ttk.Label(
            self.empty_frame,
            text="There is nothing to display yet.",
            style="EmptyHint.TLabel",
            anchor="center",
            justify="center",
        )
        self.empty_hint.pack(pady=(4, 0))
        self.empty_frame.place(relx=0.5, rely=0.56, anchor="center")
        self.empty_frame.lower()

    def _handle_double_click(self, event) -> None:
        if self.tree.identify_row(event.y) and self._on_double_click is not None:
            self._on_double_click()

    def set_empty_message(self, title: str, hint: str) -> None:
        self.empty_title.configure(text=title)
        self.empty_hint.configure(text=hint)

    def clear(self) -> None:
        self.tree.delete(*self.tree.get_children())
        self._status_by_item.clear()

    def insert_row(self, values: Sequence[object], status: str | None = None) -> None:
        normalized = status.lower() if status else None
        tags = (normalized,) if normalized else ()
        item = self.tree.insert("", "end", values=tuple(values), tags=tags)
        if normalized:
            self._status_by_item[item] = normalized

    def _refresh_selection_tags(self, _event=None) -> None:
        selected = set(self.tree.selection())
        for item, status in self._status_by_item.items():
            if not self.tree.exists(item):
                continue
            tag = f"selected_{status}" if item in selected else status
            self.tree.item(
                item,
                tags=(tag,),
                text="▶" if item in selected else "",
            )

    def finish(self) -> None:
        if self.tree.get_children():
            self.empty_frame.lower()
        else:
            self.empty_frame.lift()

    def selected_values(self) -> tuple[str, ...] | None:
        selected = self.tree.selection()
        if not selected:
            return None
        values = self.tree.item(selected[0], "values")
        return tuple(str(value) for value in values)

    def selected_id(self) -> int | None:
        values = self.selected_values()
        if not values:
            return None
        try:
            return int(values[0])
        except (TypeError, ValueError):
            return None


def center_over(window: tk.Toplevel, parent: tk.Misc) -> None:
    window.update_idletasks()
    width = window.winfo_reqwidth()
    height = window.winfo_reqheight()
    parent_x = parent.winfo_rootx()
    parent_y = parent.winfo_rooty()
    parent_width = parent.winfo_width()
    parent_height = parent.winfo_height()
    x = parent_x + max((parent_width - width) // 2, 0)
    y = parent_y + max((parent_height - height) // 2, 0)
    window.geometry(f"{width}x{height}+{x}+{y}")
