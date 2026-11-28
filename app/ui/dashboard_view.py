from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox
from tkinter import ttk

from app.ui import theme
from app.utils.constants import (
    BOOKING_CANCELLED,
    BOOKING_COMPLETED,
    BOOKING_PENDING,
    ROLE_ADMIN,
    ROLE_DRIVER,
    ROLE_USER,
)


class DashboardView(ttk.Frame):
    def __init__(self, app, parent=None):
        super().__init__(parent or app, style="TFrame")
        self.app = app

        if self.app.current_user is None:
            messagebox.showwarning("Session", "Please login first.")
            self.app.show_login()
            return

        user = self.app.current_user
        first_name = user.full_name.split()[0] if user.full_name else "there"

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 14))
        titles = ttk.Frame(header)
        titles.pack(side="left")
        ttk.Label(
            titles,
            text=f"Welcome back, {first_name}",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            titles,
            text=self._subtitle_for(user.role),
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 0))
        ttk.Button(
            header,
            text="Refresh",
            style="Secondary.TButton",
            command=self.app.show_dashboard,
        ).pack(side="right")

        stats = self._stats_for(user)
        stats_row = ttk.Frame(self)
        stats_row.pack(fill="x")
        for index, (value, label, accent) in enumerate(stats):
            stats_row.columnconfigure(index, weight=1, uniform="stat")
            self._stat_card(stats_row, index, value, label, accent)

        ttk.Label(self, text="Quick actions", style="SectionTitle.TLabel").pack(
            anchor="w", pady=(20, 8)
        )

        actions = ttk.Frame(self)
        actions.pack(fill="x")
        actions.columnconfigure(0, weight=1, uniform="action")
        actions.columnconfigure(1, weight=1, uniform="action")

        if user.role == ROLE_USER:
            self._action_card(
                actions,
                column=0,
                title="Book a ride",
                description=(
                    "Create a booking with pickup, drop-off, date, time, and car type. "
                    "The fare estimate updates as you type."
                ),
                button_text="New booking",
                command=self.app.show_booking_form,
                primary=True,
            )
            self._action_card(
                actions,
                column=1,
                title="Manage bookings",
                description=(
                    "View your booking history, edit pending trips, or cancel a ride "
                    "that is no longer needed."
                ),
                button_text="View my bookings",
                command=self.app.show_booking_list,
                primary=False,
            )
        elif user.role == ROLE_DRIVER:
            self._action_card(
                actions,
                column=0,
                columnspan=2,
                title="My assigned trips",
                description=(
                    "See the rides assigned to you, including customer, route, date, "
                    "time, fare, and current status."
                ),
                button_text="View my trips",
                command=self.app.show_driver_trips,
                primary=True,
            )
        elif user.role == ROLE_ADMIN:
            self._action_card(
                actions,
                column=0,
                columnspan=2,
                title="Operations panel",
                description=(
                    "Review every booking, assign drivers, and move bookings through "
                    "the status workflow from one screen."
                ),
                button_text="Open admin panel",
                command=self.app.show_admin_panel,
                primary=True,
            )

        ttk.Label(
            self,
            text="Tip: press Esc to return to this dashboard from any page.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(18, 0))

    @staticmethod
    def _subtitle_for(role: str) -> str:
        if role == ROLE_ADMIN:
            return "Here is the current state of the taxi operation."
        if role == ROLE_DRIVER:
            return "Here is a summary of your assigned work."
        return "Here is a summary of your bookings."

    def _stats_for(self, user) -> list[tuple[int, str, str]]:
        if user.role == ROLE_USER:
            bookings = self.app.booking_service.get_user_bookings(user.id)
            pending = sum(1 for item in bookings if item.booking_status == BOOKING_PENDING)
            completed = sum(1 for item in bookings if item.booking_status == BOOKING_COMPLETED)
            return [
                (len(bookings), "Total bookings", theme.PRIMARY),
                (pending, "Pending", theme.WARNING),
                (completed, "Completed", theme.SUCCESS),
            ]

        if user.role == ROLE_DRIVER:
            trips = self.app.booking_service.get_driver_bookings(user.id)
            today = date.today().isoformat()
            upcoming = sum(
                1
                for item in trips
                if item.scheduled_date >= today
                and item.booking_status not in (BOOKING_COMPLETED, BOOKING_CANCELLED)
            )
            completed = sum(1 for item in trips if item.booking_status == BOOKING_COMPLETED)
            return [
                (len(trips), "Assigned trips", theme.PRIMARY),
                (upcoming, "Upcoming", theme.WARNING),
                (completed, "Completed", theme.SUCCESS),
            ]

        bookings = self.app.booking_service.get_all_bookings()
        unassigned = sum(1 for item in bookings if item.assigned_driver_id is None)
        pending = sum(1 for item in bookings if item.booking_status == BOOKING_PENDING)
        return [
            (len(bookings), "Total bookings", theme.PRIMARY),
            (unassigned, "Unassigned", theme.DANGER),
            (pending, "Pending", theme.WARNING),
        ]

    @staticmethod
    def _stat_card(parent, column: int, value: int, label: str, accent: str) -> None:
        card = ttk.Frame(parent, style="StatCard.TFrame", padding=(18, 12))
        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=(0, 10) if column < 2 else 0,
        )
        tk.Frame(card, bg=accent, height=3).pack(fill="x", pady=(0, 8))
        ttk.Label(card, text=str(value), style="StatValue.TLabel").pack(anchor="w")
        ttk.Label(card, text=label, style="StatLabel.TLabel").pack(anchor="w", pady=(2, 0))

    @staticmethod
    def _action_card(
        parent,
        column: int,
        title: str,
        description: str,
        button_text: str,
        command,
        primary: bool = True,
        columnspan: int = 1,
    ) -> None:
        card = ttk.Frame(parent, style="Card.TFrame", padding=(20, 18))
        card.grid(
            row=0,
            column=column,
            columnspan=columnspan,
            sticky="nsew",
            padx=(0, 12) if column == 0 and columnspan == 1 else 0,
        )
        ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text=description,
            style="CardText.TLabel",
            wraplength=720 if columnspan == 2 else 380,
            justify="left",
        ).pack(anchor="w", pady=(6, 14))
        ttk.Button(
            card,
            text=button_text,
            style="Primary.TButton" if primary else "Secondary.TButton",
            command=command,
        ).pack(anchor="w")
