from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

from app.models.booking import Booking
from app.ui import theme
from app.ui.widgets import DataTable, center_over, status_text
from app.utils.constants import BOOKING_PENDING, BOOKING_STATUSES, CAR_TYPES
from app.utils.helpers import format_currency


class EditBookingDialog(tk.Toplevel):
    def __init__(self, parent, booking: Booking, on_save):
        super().__init__(parent)
        self.title(f"Edit booking #{booking.id}")
        self.resizable(False, False)
        self.configure(bg=theme.BACKGROUND)
        self.booking = booking
        self.on_save = on_save

        card = ttk.Frame(self, style="Card.TFrame", padding=(22, 18))
        card.pack(fill="both", expand=True, padx=10, pady=10)
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)

        ttk.Label(card, text=f"Edit booking #{booking.id}", style="CardTitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        ttk.Label(
            card,
            text="Only pending bookings can be edited.",
            style="CardText.TLabel",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 14))

        ttk.Label(card, text="Pickup location", style="Field.TLabel").grid(
            row=2, column=0, columnspan=2, sticky="w"
        )
        self.pickup_entry = ttk.Entry(card, width=46)
        self.pickup_entry.grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(4, 10)
        )
        self.pickup_entry.insert(0, booking.pickup_location)

        ttk.Label(card, text="Drop-off location", style="Field.TLabel").grid(
            row=4, column=0, columnspan=2, sticky="w"
        )
        self.dropoff_entry = ttk.Entry(card, width=46)
        self.dropoff_entry.grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(4, 10)
        )
        self.dropoff_entry.insert(0, booking.dropoff_location)

        ttk.Label(card, text="Date", style="Field.TLabel").grid(
            row=6, column=0, sticky="w", padx=(0, 8)
        )
        ttk.Label(card, text="Time", style="Field.TLabel").grid(
            row=6, column=1, sticky="w", padx=(8, 0)
        )
        self.date_entry = ttk.Entry(card, width=22)
        self.date_entry.grid(
            row=7, column=0, sticky="ew", padx=(0, 8), pady=(4, 2)
        )
        self.date_entry.insert(0, booking.scheduled_date)
        self.time_entry = ttk.Entry(card, width=22)
        self.time_entry.grid(
            row=7, column=1, sticky="ew", padx=(8, 0), pady=(4, 2)
        )
        self.time_entry.insert(0, booking.scheduled_time)

        ttk.Label(card, text="Distance (km)", style="Field.TLabel").grid(
            row=8, column=0, sticky="w", padx=(0, 8), pady=(10, 0)
        )
        ttk.Label(card, text="Car type", style="Field.TLabel").grid(
            row=8, column=1, sticky="w", padx=(8, 0), pady=(10, 0)
        )
        self.distance_entry = ttk.Entry(card, width=22)
        self.distance_entry.grid(
            row=9, column=0, sticky="ew", padx=(0, 8), pady=(4, 0)
        )
        self.distance_entry.insert(0, str(booking.distance_km))
        self.car_type_box = ttk.Combobox(
            card,
            values=CAR_TYPES,
            state="readonly",
            width=20,
        )
        self.car_type_box.grid(row=9, column=1, sticky="ew", padx=(8, 0), pady=(4, 0))
        self.car_type_box.set(booking.car_type)

        self.error_label = ttk.Label(
            card,
            text="",
            style="Error.TLabel",
            wraplength=460,
        )
        self.error_label.grid(
            row=10, column=0, columnspan=2, sticky="w", pady=(12, 4)
        )

        buttons = ttk.Frame(card, style="CardInner.TFrame")
        buttons.grid(row=11, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(
            buttons,
            text="Save changes",
            style="Primary.TButton",
            command=self._save,
        ).pack(side="left")
        ttk.Button(
            buttons,
            text="Cancel",
            style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="left", padx=8)

        for widget in (
            self.pickup_entry,
            self.dropoff_entry,
            self.date_entry,
            self.time_entry,
            self.distance_entry,
            self.car_type_box,
        ):
            widget.bind("<Control-Return>", lambda _event: self._save())

        self.bind("<Escape>", lambda _event: self.destroy())
        self.transient(parent)
        self.grab_set()
        center_over(self, parent)
        self.after_idle(self.pickup_entry.focus_set)

    def _save(self):
        self.error_label.configure(text="")
        ok, message = self.on_save(
            self.booking.id,
            self.pickup_entry.get(),
            self.dropoff_entry.get(),
            self.date_entry.get(),
            self.time_entry.get(),
            self.distance_entry.get(),
            self.car_type_box.get(),
        )
        if ok:
            self.destroy()
        else:
            self.error_label.configure(text=message)


class BookingListView(ttk.Frame):
    def __init__(self, app, parent=None):
        super().__init__(parent or app, style="TFrame")
        self.app = app
        self.bookings_by_id: dict[int, Booking] = {}
        self.all_bookings: list[Booking] = []

        if self.app.current_user is None:
            messagebox.showwarning("Session", "Please login first.")
            self.app.show_login()
            return

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="My bookings", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Search your trips, edit pending bookings, or cancel a ride.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 8))

        ttk.Button(
            toolbar,
            text="Refresh",
            style="Secondary.TButton",
            command=self.refresh_bookings,
        ).pack(side="left")

        ttk.Label(toolbar, text="Search", style="Muted.TLabel").pack(
            side="left", padx=(14, 6)
        )
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=24)
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", lambda _event: self._apply_filters())

        ttk.Label(toolbar, text="Status", style="Muted.TLabel").pack(
            side="left", padx=(12, 6)
        )
        self.status_filter = ttk.Combobox(
            toolbar,
            values=["All statuses"] + [status_text(status) for status in BOOKING_STATUSES],
            state="readonly",
            width=14,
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

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(0, 8))
        ttk.Button(
            actions,
            text="Edit selected",
            style="Secondary.TButton",
            command=self.on_edit_selected,
        ).pack(side="left")
        ttk.Button(
            actions,
            text="Cancel selected",
            style="Danger.TButton",
            command=self.on_cancel_selected,
        ).pack(side="left", padx=8)
        ttk.Label(
            actions,
            text="Tip: double-click a row to edit it.",
            style="Muted.TLabel",
        ).pack(side="right")

        columns = (
            "id",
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
            "pickup": "Pickup",
            "dropoff": "Drop-off",
            "date": "Date",
            "time": "Time",
            "car": "Car",
            "driver": "Driver",
            "fare": "Fare",
            "status": "Status",
        }
        widths = {
            "id": 50,
            "pickup": 150,
            "dropoff": 150,
            "date": 95,
            "time": 65,
            "car": 80,
            "driver": 150,
            "fare": 80,
            "status": 90,
        }
        self.table = DataTable(
            self,
            columns=columns,
            headings=headings,
            widths=widths,
            height=16,
            on_double_click=self.on_edit_selected,
        )
        self.table.pack(fill="both", expand=True)

        self.app.set_escape_action(self.app.show_dashboard)
        self.refresh_bookings()

    def refresh_bookings(self) -> None:
        self.all_bookings = self.app.booking_service.get_user_bookings(
            self.app.current_user.id
        )
        self.bookings_by_id = {booking.id: booking for booking in self.all_bookings}
        self._apply_filters()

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
            self.table.insert_row(
                (
                    booking.id,
                    booking.pickup_location,
                    booking.dropoff_location,
                    booking.scheduled_date,
                    booking.scheduled_time,
                    booking.car_type,
                    booking.driver_name or "Unassigned",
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
                "Create your first booking to see it here.",
            )
        elif not filtered:
            self.table.set_empty_message(
                "No matching bookings",
                "Try a different search term or status filter.",
            )

    def on_cancel_selected(self) -> None:
        booking_id = self.table.selected_id()
        if booking_id is None:
            messagebox.showwarning("Booking", "Select a booking first.")
            return

        confirmed = messagebox.askyesno(
            "Cancel booking",
            "Cancel the selected booking? This cannot be undone.",
        )
        if not confirmed:
            return

        ok, message = self.app.booking_service.cancel_booking(
            self.app.current_user.id, booking_id
        )
        if not ok:
            messagebox.showerror("Cancel failed", message)
            return

        self.app.set_status(message, "success")
        self.refresh_bookings()

    def on_edit_selected(self) -> None:
        booking_id = self.table.selected_id()
        if booking_id is None:
            messagebox.showwarning("Booking", "Select a booking first.")
            return

        booking = self.bookings_by_id.get(booking_id)
        if booking is None:
            messagebox.showerror("Booking", "Booking not found.")
            return
        if booking.booking_status != BOOKING_PENDING:
            messagebox.showwarning(
                "Booking",
                "Only pending bookings can be edited.",
            )
            return

        EditBookingDialog(self, booking, self._save_booking_edits)

    def _save_booking_edits(
        self,
        booking_id: int,
        pickup_location: str,
        dropoff_location: str,
        scheduled_date: str,
        scheduled_time: str,
        distance_text: str,
        car_type: str,
    ) -> tuple[bool, str]:
        ok, message, _ = self.app.booking_service.update_booking(
            user_id=self.app.current_user.id,
            booking_id=booking_id,
            pickup_location=pickup_location,
            dropoff_location=dropoff_location,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            distance_text=distance_text,
            car_type=car_type,
        )
        if not ok:
            return False, message

        self.app.set_status(message, "success")
        self.refresh_bookings()
        return True, message
