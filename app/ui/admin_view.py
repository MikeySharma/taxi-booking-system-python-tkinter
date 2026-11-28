from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

from app.models.booking import Booking
from app.ui.widgets import DataTable, status_text
from app.utils.constants import BOOKING_STATUSES, ROLE_ADMIN
from app.utils.helpers import format_currency


class AdminView(ttk.Frame):
    def __init__(self, app, parent=None):
        super().__init__(parent or app, style="TFrame")
        self.app = app
        self.driver_id_by_label: dict[str, int] = {}
        self.bookings_by_id: dict[int, Booking] = {}
        self.all_bookings: list[Booking] = []

        if self.app.current_user is None:
            messagebox.showwarning("Session", "Please login first.")
            self.app.show_login()
            return
        if self.app.current_user.role != ROLE_ADMIN:
            messagebox.showerror("Access denied", "Admin access only.")
            self.app.show_dashboard()
            return

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="Admin panel", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Review bookings, assign drivers, and update trip statuses.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 8))

        ttk.Button(
            toolbar,
            text="Refresh",
            style="Secondary.TButton",
            command=self.refresh,
        ).pack(side="left")

        ttk.Label(toolbar, text="Search", style="Muted.TLabel").pack(
            side="left", padx=(14, 6)
        )
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=22)
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", lambda _event: self._apply_filters())

        ttk.Label(toolbar, text="Status", style="Muted.TLabel").pack(
            side="left", padx=(12, 6)
        )
        self.status_filter = ttk.Combobox(
            toolbar,
            values=["All statuses"] + [status_text(status) for status in BOOKING_STATUSES],
            state="readonly",
            width=13,
        )
        self.status_filter.set("All statuses")
        self.status_filter.pack(side="left")
        self.status_filter.bind(
            "<<ComboboxSelected>>", lambda _event: self._apply_filters()
        )
        ttk.Button(
            toolbar,
            text="Clear",
            style="Secondary.TButton",
            width=6,
            command=self._clear_filters,
        ).pack(side="left", padx=(6, 0))

        ttk.Button(
            toolbar,
            text="Back",
            style="Secondary.TButton",
            command=self.app.show_dashboard,
        ).pack(side="right")
        self.count_label = ttk.Label(toolbar, text="", style="Muted.TLabel")
        self.count_label.pack(side="right", padx=(0, 12))

        action_card = ttk.Frame(self, style="Card.TFrame", padding=(16, 12))
        action_card.pack(fill="x", pady=(0, 8))
        action_card.columnconfigure(1, weight=1)

        ttk.Label(action_card, text="Selected", style="Field.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.selection_label = ttk.Label(
            action_card,
            text="Select a booking from the table below.",
            style="CardText.TLabel",
            wraplength=880,
            justify="left",
        )
        self.selection_label.grid(
            row=0, column=1, sticky="w", padx=(10, 0)
        )

        controls = ttk.Frame(action_card, style="CardInner.TFrame")
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))

        ttk.Label(controls, text="Status", style="Field.TLabel").pack(side="left")
        self.status_box = ttk.Combobox(
            controls,
            values=[status_text(status) for status in BOOKING_STATUSES],
            state="readonly",
            width=14,
        )
        self.status_box.set(status_text(BOOKING_STATUSES[0]))
        self.status_box.pack(side="left", padx=(6, 8))
        self.update_button = ttk.Button(
            controls,
            text="Update status",
            style="Primary.TButton",
            command=self.update_selected_status,
        )
        self.update_button.pack(side="left")
        self.update_button.state(["disabled"])

        ttk.Label(controls, text="Driver", style="Field.TLabel").pack(
            side="left", padx=(24, 6)
        )
        self.driver_box = ttk.Combobox(controls, state="readonly", width=30)
        self.driver_box.pack(side="left")
        self.assign_button = ttk.Button(
            controls,
            text="Assign driver",
            style="Primary.TButton",
            command=self.assign_selected_driver,
        )
        self.assign_button.pack(side="left", padx=(8, 0))
        self.assign_button.state(["disabled"])

        columns = (
            "id",
            "customer",
            "pickup",
            "dropoff",
            "date",
            "time",
            "car",
            "driver",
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
            "driver": "Assigned driver",
            "fare": "Fare",
            "status": "Status",
        }
        widths = {
            "id": 50,
            "customer": 160,
            "pickup": 110,
            "dropoff": 110,
            "date": 95,
            "time": 65,
            "car": 75,
            "driver": 150,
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
        self.table.tree.bind("<<TreeviewSelect>>", self._on_select, add="+")

        self.app.set_escape_action(self.app.show_dashboard)
        self.refresh()

    def refresh_drivers(self) -> None:
        drivers = self.app.user_repo.list_drivers()
        self.driver_id_by_label = {
            f"{driver.full_name} ({driver.email})": driver.id for driver in drivers
        }
        labels = list(self.driver_id_by_label.keys())
        self.driver_box["values"] = labels
        current = self.driver_box.get()
        if labels:
            if current not in labels:
                self.driver_box.set(labels[0])
        else:
            self.driver_box.set("")

    def refresh(self) -> None:
        self.refresh_drivers()
        self.all_bookings = self.app.booking_service.get_all_bookings()
        self.bookings_by_id = {booking.id: booking for booking in self.all_bookings}
        self._apply_filters()
        self._on_select()

    def _clear_filters(self) -> None:
        self.search_var.set("")
        self.status_filter.set("All statuses")
        self._apply_filters()

    def _apply_filters(self) -> None:
        query = self.search_var.get().strip().lower()
        selected_status = self.status_filter.get()
        status = None if selected_status == "All statuses" else selected_status.lower()

        filtered = []
        for booking in self.all_bookings:
            if status is not None and booking.booking_status != status:
                continue
            haystack = " ".join(
                [
                    str(booking.id),
                    booking.user_name or "",
                    booking.user_email or "",
                    booking.pickup_location,
                    booking.dropoff_location,
                    booking.scheduled_date,
                    booking.car_type,
                    booking.driver_name or "",
                    booking.booking_status,
                ]
            ).lower()
            if query and query not in haystack:
                continue
            filtered.append(booking)

        self.table.clear()
        for booking in filtered:
            customer_name = booking.user_name or f"User #{booking.user_id}"
            driver_name = booking.driver_name or "Unassigned"
            self.table.insert_row(
                (
                    booking.id,
                    customer_name,
                    booking.pickup_location,
                    booking.dropoff_location,
                    booking.scheduled_date,
                    booking.scheduled_time,
                    booking.car_type,
                    driver_name,
                    format_currency(booking.fare_amount),
                    status_text(booking.booking_status),
                ),
                status=booking.booking_status,
            )
        self.table.finish()

        self.count_label.configure(
            text=f"Showing {len(filtered)} of {len(self.all_bookings)} bookings"
        )
        if not self.all_bookings:
            self.table.set_empty_message(
                "No bookings yet",
                "Bookings will appear here when customers create them.",
            )
        elif not filtered:
            self.table.set_empty_message(
                "No matching bookings",
                "Try a different search term or status filter.",
            )

    def _on_select(self, _event=None) -> None:
        booking_id = self.table.selected_id()
        booking = self.bookings_by_id.get(booking_id) if booking_id is not None else None
        if booking is None:
            self.selection_label.configure(
                text="Select a booking from the table below."
            )
            self.update_button.state(["disabled"])
            self.assign_button.state(["disabled"])
            return

        customer = booking.user_name or f"User #{booking.user_id}"
        if booking.user_email:
            customer = f"{customer} ({booking.user_email})"
        self.selection_label.configure(
            text=(
                f"#{booking.id} · {customer} · "
                f"{booking.pickup_location} → {booking.dropoff_location} · "
                f"{booking.scheduled_date} {booking.scheduled_time}"
            )
        )
        self.status_box.set(status_text(booking.booking_status))
        if booking.driver_name and booking.driver_email:
            driver_label = f"{booking.driver_name} ({booking.driver_email})"
            if driver_label in self.driver_id_by_label:
                self.driver_box.set(driver_label)
        self.update_button.state(["!disabled"])
        self.assign_button.state(["!disabled"])

    def update_selected_status(self) -> None:
        booking_id = self.table.selected_id()
        if booking_id is None:
            messagebox.showwarning("Admin", "Select a booking first.")
            return

        status = self.status_box.get().strip().lower()
        ok, message = self.app.booking_service.admin_update_status(booking_id, status)
        if not ok:
            messagebox.showerror("Admin", message)
            return

        self.app.set_status(message, "success")
        self.refresh()

    def assign_selected_driver(self) -> None:
        booking_id = self.table.selected_id()
        if booking_id is None:
            messagebox.showwarning("Admin", "Select a booking first.")
            return

        label = self.driver_box.get().strip()
        driver_id = self.driver_id_by_label.get(label)
        if driver_id is None:
            messagebox.showwarning("Admin", "Select a valid driver.")
            return

        ok, message = self.app.booking_service.assign_driver(booking_id, driver_id)
        if not ok:
            messagebox.showerror("Assign driver", message)
            return

        self.app.set_status(message, "success")
        self.refresh()
