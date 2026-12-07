from __future__ import annotations

from tkinter import ttk

from app.ui.widgets import PasswordEntry


class LoginView(ttk.Frame):
    def __init__(self, app, parent=None):
        super().__init__(parent or app, style="TFrame")
        self.app = app

        card = ttk.Frame(self, style="Card.TFrame")
        card.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Frame(card, style="Accent.TFrame", height=5).pack(fill="x")

        body = ttk.Frame(card, style="CardInner.TFrame", padding=(38, 30))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)

        ttk.Label(body, text="Welcome back", style="AuthTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            body,
            text="Sign in to manage bookings, drivers, and trips.",
            style="AuthSubtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 20))

        ttk.Label(body, text="Email", style="Field.TLabel").grid(row=2, column=0, sticky="w")
        self.email_entry = ttk.Entry(body, width=38)
        self.email_entry.grid(row=3, column=0, sticky="ew", pady=(4, 12))

        ttk.Label(body, text="Password", style="Field.TLabel").grid(row=4, column=0, sticky="w")
        self.password_field = PasswordEntry(body, width=30)
        self.password_field.grid(row=5, column=0, sticky="ew", pady=(4, 4))

        self.error_label = ttk.Label(body, text="", style="Error.TLabel", wraplength=360)
        self.error_label.grid(row=6, column=0, sticky="w", pady=(4, 8))

        ttk.Button(
            body,
            text="Sign in",
            style="Primary.TButton",
            command=self.on_login,
        ).grid(row=7, column=0, sticky="ew", pady=(2, 8))

        ttk.Button(
            body,
            text="Create a new account",
            style="Secondary.TButton",
            command=self.app.show_register,
        ).grid(row=8, column=0, sticky="ew")

        ttk.Frame(body, style="Divider.TFrame", height=1).grid(
            row=9, column=0, sticky="ew", pady=(20, 12)
        )
        ttk.Label(body, text="Demo accounts", style="Hint.TLabel").grid(
            row=10, column=0, sticky="w"
        )
        ttk.Label(
            body,
            text=(
                "Customer: alice@student.local / Alice@123\n"
                "Driver: driver1@taxi.local / Driver@123\n"
                "Admin: admin@taxi.local / Admin@123"
            ),
            style="Hint.TLabel",
            justify="left",
        ).grid(row=11, column=0, sticky="w", pady=(2, 0))

        self.email_entry.bind("<Return>", lambda _event: self.on_login())
        self.password_field.bind_return(self.on_login)
        self.after_idle(self.email_entry.focus_set)

    def on_login(self):
        self.error_label.configure(text="")
        email = self.email_entry.get().strip()
        password = self.password_field.get()

        ok, message, user = self.app.auth_service.login(email, password)
        if not ok or user is None:
            self.error_label.configure(text=message)
            self.password_field.entry.selection_range(0, "end")
            self.password_field.focus_set()
            return

        self.app.login_user(user)
