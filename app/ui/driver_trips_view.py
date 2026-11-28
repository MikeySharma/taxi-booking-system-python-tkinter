from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import messagebox
from tkinter import ttk

from app.ui import theme
from app.ui.widgets import DataTable, status_text
from app.utils.constants import BOOKING_CANCELLED, BOOKING_COMPLETED, ROLE_DRIVER
from app.utils.helpers import format_currency


class DriverTripsView(ttk.Frame):
    def __init__(self, app, parent=None):
        super().__init__(parent or app, style="TFrame")
        self.app = app

        if self.app.current_user is None:
            messagebox.showwarning("Session", "Please login first.")
            self.app.show_login()
            return
        if self.app.current_user.role != ROLE_DRIVER:
            messagebox.showerror("Access denied", "Driver access only.")
            self.app.show_dashboard()
            return

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="My assigned trips", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="See the rides assigned to you, including route, time, and fare.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        stats_row = ttk.Frame(self)
        stats_row.pack(fill="x")
        for index in range(3):
            stats_row.columnconfigure(index, weight=1, uniform="stat")
        self.total_value = self._stat_card(stats_row, 0, "Assigned trips", theme.PRIMARY)
        self.upcoming_value = self._stat_card(stats_row, 1, "Upcoming", theme.WARNING)
        self.completed_value = self._stat_card(stats_row, 2, "Completed", theme.SUCCESS)

        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(14, 8))
        ttk.Button(
            toolbar,
            text="Refresh",
            style="Secondary.TButton",
            command=self.refresh,
        ).pack(side="left")
        ttk.Button(
            toolbar,
            text="Back",
            style="Secondary.TButton",
            command=self.app.show_dashboard,
        ).pack(side="right")
        self.count_label = ttk.Label(toolbar, text="", style="Muted.TLabel")
        self.count_label.pack(side="right", padx=(0, 12))

        columns = (
            "id",
            "customer",
            "pickup",
            "dropoff",
            "date",
            "time",
            "car",
            "fare",
            "status",
        )
        headings = {
            "id": "ID",
            "customer": "Customer",
            "pickup": "Pickup",
            "dropoff": "Drop-off",
            "date": "Date",
            "time": "Time",
            "car": "Car",
            "fare": "Fare",
            "status": "Status",
        }
        widths = {
            "id": 50,
            "customer": 170,
            "pickup": 140,
            "dropoff": 140,
            "date": 95,
            "time": 65,
            "car": 80,
            "fare": 80,
            "status": 90,
        }
        self.table = DataTable(
            self,
            columns=columns,
            headings=headings,
            widths=widths,
            height=14,
        )
        self.table.pack(fill="both", expand=True)

        self.app.set_escape_action(self.app.show_dashboard)
        self.refresh()

    @staticmethod
    def _stat_card(parent, column: int, label: str, accent: str) -> ttk.Label:
        card = ttk.Frame(parent, style="StatCard.TFrame", padding=(18, 12))
        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=(0, 10) if column < 2 else 0,
        )
        tk.Frame(card, bg=accent, height=3).pack(fill="x", pady=(0, 8))
        value_label = ttk.Label(card, text="0", style="StatValue.TLabel")
        value_label.pack(anchor="w")
        ttk.Label(card, text=label, style="StatLabel.TLabel").pack(
            anchor="w", pady=(2, 0)
        )
        return value_label

    def refresh(self) -> None:
        trips = self.app.booking_service.get_driver_bookings(self.app.current_user.id)
        trips.sort(
            key=lambda item: (
                item.booking_status in (BOOKING_COMPLETED, BOOKING_CANCELLED),
                item.scheduled_date,
                item.scheduled_time,
            )
        )

        today = date.today().isoformat()
        upcoming = sum(
            1
            for item in trips
            if item.scheduled_date >= today
            and item.booking_status not in (BOOKING_COMPLETED, BOOKING_CANCELLED)
        )
        completed = sum(
            1 for item in trips if item.booking_status == BOOKING_COMPLETED
        )

        self.total_value.configure(text=str(len(trips)))
        self.upcoming_value.configure(text=str(upcoming))
        self.completed_value.configure(text=str(completed))
        self.count_label.configure(text=f"{len(trips)} trips")

        self.table.clear()
        for trip in trips:
            customer = trip.user_name or f"User #{trip.user_id}"
            self.table.insert_row(
                (
                    trip.id,
                    customer,
                    trip.pickup_location,
                    trip.dropoff_location,
                    trip.scheduled_date,
                    trip.scheduled_time,
                    trip.car_type,
                    format_currency(trip.fare_amount),
                    status_text(trip.booking_status),
                ),
                status=trip.booking_status,
            )
        self.table.finish()

        if not trips:
            self.table.set_empty_message(
                "No trips assigned",
                "Trips assigned by an administrator will appear here.",
            )
