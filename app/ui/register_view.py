from __future__ import annotations

from tkinter import ttk

from app.ui.widgets import PasswordEntry


class RegisterView(ttk.Frame):
    def __init__(self, app, parent=None):
        super().__init__(parent or app, style="TFrame")
        self.app = app

        card = ttk.Frame(self, style="Card.TFrame")
        card.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Frame(card, style="Accent.TFrame", height=5).pack(fill="x")

        body = ttk.Frame(card, style="CardInner.TFrame", padding=(34, 26))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1, uniform="form")
        body.columnconfigure(1, weight=1, uniform="form")

        ttk.Label(body, text="Create your account", style="AuthTitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        ttk.Label(
            body,
            text="Register as a customer to start booking rides.",
            style="AuthSubtitle.TLabel",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 18))

        ttk.Label(body, text="Full name", style="Field.TLabel").grid(
            row=2, column=0, columnspan=2, sticky="w"
        )
        self.full_name_entry = ttk.Entry(body, width=52)
        self.full_name_entry.grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(4, 10)
        )

        ttk.Label(body, text="Address", style="Field.TLabel").grid(
            row=4, column=0, columnspan=2, sticky="w"
        )
        self.address_entry = ttk.Entry(body, width=52)
        self.address_entry.grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(4, 10)
        )

        ttk.Label(body, text="Phone", style="Field.TLabel").grid(
            row=6, column=0, sticky="w", padx=(0, 10)
        )
        ttk.Label(body, text="Email", style="Field.TLabel").grid(
            row=6, column=1, sticky="w", padx=(10, 0)
        )
        self.phone_entry = ttk.Entry(body, width=26)
        self.phone_entry.grid(
            row=7, column=0, sticky="ew", pady=(4, 10), padx=(0, 10)
        )
        self.email_entry = ttk.Entry(body, width=26)
        self.email_entry.grid(
            row=7, column=1, sticky="ew", pady=(4, 10), padx=(10, 0)
        )

        ttk.Label(body, text="Password", style="Field.TLabel").grid(
            row=8, column=0, sticky="w", padx=(0, 10)
        )
        ttk.Label(body, text="Confirm password", style="Field.TLabel").grid(
            row=8, column=1, sticky="w", padx=(10, 0)
        )
        self.password_field = PasswordEntry(body, width=20)
        self.password_field.grid(
            row=9, column=0, sticky="ew", padx=(0, 10)
        )
        self.confirm_field = PasswordEntry(body, width=20)
        self.confirm_field.grid(
            row=9, column=1, sticky="ew", padx=(10, 0)
        )

        ttk.Label(
            body,
            text="Passwords must be at least 6 characters.",
            style="Hint.TLabel",
        ).grid(row=10, column=0, columnspan=2, sticky="w", pady=(6, 0))

        self.error_label = ttk.Label(
            body,
            text="",
            style="Error.TLabel",
            wraplength=560,
        )
        self.error_label.grid(row=11, column=0, columnspan=2, sticky="w", pady=(6, 6))

        ttk.Button(
            body,
            text="Create account",
            style="Primary.TButton",
            command=self.on_register,
        ).grid(row=12, column=0, columnspan=2, sticky="ew", pady=(2, 8))

        ttk.Button(
            body,
            text="Back to sign in",
            style="Secondary.TButton",
            command=self.app.show_login,
        ).grid(row=13, column=0, columnspan=2, sticky="ew")

        for widget in (
            self.full_name_entry,
            self.address_entry,
            self.phone_entry,
            self.email_entry,
            self.password_field.entry,
            self.confirm_field.entry,
        ):
            widget.bind("<Return>", lambda _event: self.on_register())

        self.app.set_escape_action(self.app.show_login)
        self.after_idle(self.full_name_entry.focus_set)

    def on_register(self):
        self.error_label.configure(text="")
        ok, message, user = self.app.auth_service.register(
            full_name=self.full_name_entry.get(),
            address=self.address_entry.get(),
            phone=self.phone_entry.get(),
            email=self.email_entry.get(),
            password=self.password_field.get(),
            confirm_password=self.confirm_field.get(),
        )
        if not ok or user is None:
            self.error_label.configure(text=message)
            return

        self.app.show_login()
        self.app.set_status("Account created successfully. Please sign in.", "success")
