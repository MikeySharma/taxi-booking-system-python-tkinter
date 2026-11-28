from __future__ import annotations

from datetime import datetime, timedelta
from tkinter import messagebox
from tkinter import ttk

from app.utils.constants import (
    BASE_FARE,
    CAR_TYPE_MULTIPLIER,
    CAR_TYPES,
    PER_KM_RATE,
)
from app.utils.helpers import format_currency


class BookingFormView(ttk.Frame):
    def __init__(self, app, parent=None):
        super().__init__(parent or app, style="TFrame")
        self.app = app

        if self.app.current_user is None:
            messagebox.showwarning("Session", "Please login first.")
            self.app.show_login()
            return

        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        ttk.Label(header, text="Create a booking", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Enter the trip details. The fare estimate updates as you type.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        form = ttk.Frame(self, style="Card.TFrame", padding=(22, 18))
        form.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Pickup location", style="Field.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        self.pickup_entry = ttk.Entry(form, width=50)
        self.pickup_entry.grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(4, 12)
        )

        ttk.Label(form, text="Drop-off location", style="Field.TLabel").grid(
            row=2, column=0, columnspan=2, sticky="w"
        )
        self.dropoff_entry = ttk.Entry(form, width=50)
        self.dropoff_entry.grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(4, 12)
        )

        ttk.Label(form, text="Date", style="Field.TLabel").grid(
            row=4, column=0, sticky="w", padx=(0, 8)
        )
        ttk.Label(form, text="Time", style="Field.TLabel").grid(
            row=4, column=1, sticky="w", padx=(8, 0)
        )
        self.date_entry = ttk.Entry(form, width=24)
        self.date_entry.grid(
            row=5, column=0, sticky="ew", pady=(4, 2), padx=(0, 8)
        )
        self.time_entry = ttk.Entry(form, width=24)
        self.time_entry.grid(
            row=5, column=1, sticky="ew", pady=(4, 2), padx=(8, 0)
        )
        ttk.Label(form, text="Format: YYYY-MM-DD", style="Hint.TLabel").grid(
            row=6, column=0, sticky="w", padx=(0, 8), pady=(0, 12)
        )
        ttk.Label(form, text="24-hour HH:MM", style="Hint.TLabel").grid(
            row=6, column=1, sticky="w", padx=(8, 0), pady=(0, 12)
        )

        ttk.Label(form, text="Distance (km)", style="Field.TLabel").grid(
            row=7, column=0, sticky="w", padx=(0, 8)
        )
        ttk.Label(form, text="Car type", style="Field.TLabel").grid(
            row=7, column=1, sticky="w", padx=(8, 0)
        )
        self.distance_entry = ttk.Entry(form, width=24)
        self.distance_entry.grid(
            row=8, column=0, sticky="ew", padx=(0, 8)
        )
        self.car_type_box = ttk.Combobox(
            form,
            values=CAR_TYPES,
            state="readonly",
            width=22,
        )
        self.car_type_box.grid(row=8, column=1, sticky="ew", padx=(8, 0))
        self.car_type_box.set(CAR_TYPES[0])

        self.error_label = ttk.Label(
            form,
            text="",
            style="Error.TLabel",
            wraplength=560,
        )
        self.error_label.grid(
            row=9, column=0, columnspan=2, sticky="w", pady=(12, 4)
        )

        actions = ttk.Frame(form, style="CardInner.TFrame")
        actions.grid(row=10, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(
            actions,
            text="Create booking",
            style="Primary.TButton",
            width=15,
            command=self.on_create_booking,
        ).pack(side="left")
        ttk.Button(
            actions,
            text="Reset",
            style="Secondary.TButton",
            width=8,
            command=self.reset_form,
        ).pack(side="left", padx=8)
        ttk.Button(
            actions,
            text="Back",
            style="Secondary.TButton",
            width=8,
            command=self.app.show_dashboard,
        ).pack(side="left")

        summary = ttk.Frame(self, style="Card.TFrame", padding=(22, 18))
        summary.grid(row=1, column=1, sticky="nsew")
        summary.columnconfigure(0, weight=1)

        ttk.Label(summary, text="Fare estimate", style="CardTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            summary,
            text="Updates as you enter the distance.",
            style="CardText.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 14))

        self.fare_value = ttk.Label(summary, text="—", style="FareValue.TLabel")
        self.fare_value.grid(row=2, column=0, sticky="w")
        ttk.Label(summary, text="Estimated total", style="FareRow.TLabel").grid(
            row=3, column=0, sticky="w", pady=(0, 14)
        )

        ttk.Frame(summary, style="Divider.TFrame", height=1).grid(
            row=4, column=0, sticky="ew", pady=(0, 12)
        )

        breakdown = ttk.Frame(summary, style="CardInner.TFrame")
        breakdown.grid(row=5, column=0, sticky="ew")
        breakdown.columnconfigure(0, weight=1)
        self._breakdown_row(breakdown, 0, "Base fare", "$0.00", "base_value")
        self._breakdown_row(breakdown, 1, "Distance", "—", "distance_value")
        self._breakdown_row(breakdown, 2, "Car type", "Standard ×1.0", "car_value")

        ttk.Frame(summary, style="Divider.TFrame", height=1).grid(
            row=6, column=0, sticky="ew", pady=(12, 10)
        )
        ttk.Label(
            summary,
            text="The final fare is confirmed when the booking is created.",
            style="Hint.TLabel",
            wraplength=300,
            justify="left",
        ).grid(row=7, column=0, sticky="w")

        now = datetime.now() + timedelta(hours=1)
        self.date_entry.insert(0, now.strftime("%Y-%m-%d"))
        self.time_entry.insert(0, now.strftime("%H:%M"))

        self.distance_entry.bind("<KeyRelease>", self._update_estimate)
        self.car_type_box.bind("<<ComboboxSelected>>", self._update_estimate)
        for widget in (
            self.pickup_entry,
            self.dropoff_entry,
            self.date_entry,
            self.time_entry,
            self.distance_entry,
            self.car_type_box,
        ):
            widget.bind("<Control-Return>", lambda _event: self.on_create_booking())

        self.app.set_escape_action(self.app.show_dashboard)
        self.after_idle(self.pickup_entry.focus_set)
        self._update_estimate()

    def _breakdown_row(
        self,
        parent: ttk.Frame,
        row: int,
        label: str,
        value: str,
        attribute: str,
    ) -> None:
        ttk.Label(parent, text=label, style="FareRow.TLabel").grid(
            row=row, column=0, sticky="w", pady=3
        )
        value_label = ttk.Label(parent, text=value, style="FareAmount.TLabel")
        value_label.grid(row=row, column=1, sticky="e", pady=3)
        setattr(self, attribute, value_label)

    def _update_estimate(self, _event=None) -> None:
        car_type = self.car_type_box.get() or CAR_TYPES[0]
        multiplier = CAR_TYPE_MULTIPLIER.get(car_type, 1.0)
        self.car_value.configure(text=f"{car_type} ×{multiplier:g}")
        self.base_value.configure(text=format_currency(BASE_FARE))

        try:
            distance = float(self.distance_entry.get().strip())
        except ValueError:
            distance = None

        if distance is None or distance <= 0:
            self.fare_value.configure(text="—")
            self.distance_value.configure(text="—")
            return

        distance_cost = distance * PER_KM_RATE
        self.distance_value.configure(
            text=f"{distance:g} km × {format_currency(PER_KM_RATE)} = {format_currency(distance_cost)}"
        )
        try:
            fare = self.app.fare_service.calculate_fare(distance, car_type)
        except ValueError:
            self.fare_value.configure(text="—")
            return
        self.fare_value.configure(text=format_currency(fare))

    def reset_form(self) -> None:
        for entry in (
            self.pickup_entry,
            self.dropoff_entry,
            self.date_entry,
            self.time_entry,
            self.distance_entry,
        ):
            entry.delete(0, "end")

        now = datetime.now() + timedelta(hours=1)
        self.date_entry.insert(0, now.strftime("%Y-%m-%d"))
        self.time_entry.insert(0, now.strftime("%H:%M"))
        self.car_type_box.set(CAR_TYPES[0])
        self.error_label.configure(text="")
        self._update_estimate()
        self.pickup_entry.focus_set()

    def on_create_booking(self) -> None:
        self.error_label.configure(text="")
        ok, message, booking = self.app.booking_service.create_booking(
            user_id=self.app.current_user.id,
            pickup_location=self.pickup_entry.get(),
            dropoff_location=self.dropoff_entry.get(),
            scheduled_date=self.date_entry.get(),
            scheduled_time=self.time_entry.get(),
            distance_text=self.distance_entry.get(),
            car_type=self.car_type_box.get(),
        )
        if not ok or booking is None:
            self.error_label.configure(text=message)
            return

        self.app.show_booking_list()
        self.app.set_status(
            f"Booking #{booking.id} created. Estimated fare {format_currency(booking.fare_amount)}.",
            "success",
        )
