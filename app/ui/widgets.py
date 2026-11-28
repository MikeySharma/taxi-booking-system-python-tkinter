from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Sequence

from app.utils.constants import BOOKING_STATUSES


STATUS_LABELS = {status: status.replace("_", " ").title() for status in BOOKING_STATUSES}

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
    return STATUS_LABELS.get(status, status.replace("_", " ").title())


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
        columns: Sequence[str],
        headings: dict[str, str],
        widths: dict[str, int],
        height: int = 16,
        on_double_click: Callable[[], None] | None = None,
    ):
        super().__init__(parent, style="Card.TFrame", padding=8)

        self.tree = ttk.Treeview(
            self,
            columns=tuple(columns),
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

        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], minwidth=45, anchor="center")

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

        self._empty_title = "No records found"
        self._empty_hint = "There is nothing to display yet."
        self.empty_frame = ttk.Frame(self, style="CardInner.TFrame")
        self.empty_title = ttk.Label(
            self.empty_frame,
            text=self._empty_title,
            style="EmptyTitle.TLabel",
            anchor="center",
        )
        self.empty_title.pack()
        self.empty_hint = ttk.Label(
            self.empty_frame,
            text=self._empty_hint,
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
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._status_by_item.clear()

    def insert_row(self, values: Sequence[object], status: str | None = None) -> None:
        tags: tuple[str, ...] = ()
        normalized = status.lower() if status else None
        if normalized:
            tags = (normalized,)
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

    def select_first(self) -> None:
        children = self.tree.get_children()
        if children:
            self.tree.selection_set(children[0])
            self.tree.focus(children[0])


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
