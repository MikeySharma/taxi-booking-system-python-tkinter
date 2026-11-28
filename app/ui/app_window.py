from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from app.config import APP_GEOMETRY, APP_TITLE
from app.db.connection import get_db
from app.repositories.booking_repository import BookingRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
from app.services.fare_service import FareService
from app.ui import theme
from app.ui.theme import apply_theme
from app.utils.constants import ROLE_ADMIN, ROLE_DRIVER


STATUS_KINDS = {
    "info": (theme.STATUS_BAR_BG, theme.TEXT_MUTED),
    "success": (theme.SUCCESS_LIGHT, theme.SUCCESS),
    "warning": (theme.WARNING_LIGHT, theme.WARNING),
    "error": (theme.DANGER_LIGHT, theme.DANGER),
}


class AppWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(APP_GEOMETRY)
        self.minsize(1000, 660)

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        apply_theme(self, self.style)
        self._set_window_icon()
        self._center_window()

        self.current_user = None
        self.current_frame: ttk.Frame | None = None
        self._status_job = None
        self._escape_binding = None

        self.db = get_db()
        self.user_repo = UserRepository(self.db)
        self.booking_repo = BookingRepository(self.db)
        self.auth_service = AuthService(self.user_repo)
        self.fare_service = FareService()
        self.booking_service = BookingService(self.booking_repo, self.fare_service, self.user_repo)

        self._build_chrome()
        self.show_login()

    # ------------------------------------------------------------------
    # Window chrome
    # ------------------------------------------------------------------
    def _set_window_icon(self) -> None:
        icon = tk.PhotoImage(width=32, height=32)
        icon.put(theme.PRIMARY, to=(0, 0, 32, 32))
        icon.put("#ffffff", to=(6, 7, 26, 11))
        icon.put("#ffffff", to=(14, 7, 18, 26))
        self.iconphoto(True, icon)
        self._icon = icon

    def _center_window(self) -> None:
        try:
            width, height = (int(part) for part in APP_GEOMETRY.lower().split("x"))
        except ValueError:
            return
        self.update_idletasks()
        x = max((self.winfo_screenwidth() - width) // 2, 0)
        y = max((self.winfo_screenheight() - height) // 2 - 20, 0)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_chrome(self) -> None:
        self.appbar = tk.Frame(self, bg=theme.NAVY, height=58)
        self.appbar.pack(fill="x", side="top")
        self.appbar.pack_propagate(False)

        brand = tk.Frame(self.appbar, bg=theme.NAVY)
        brand.pack(side="left", padx=22, pady=8)
        tk.Label(
            brand,
            text="Taxi Booking System",
            bg=theme.NAVY,
            fg="#ffffff",
            font=(theme.FONT_FAMILY, 14, "bold"),
        ).pack(anchor="w")
        tk.Label(
            brand,
            text="CIS093-1  ·  Assessment 2",
            bg=theme.NAVY,
            fg="#94a3b8",
            font=(theme.FONT_FAMILY, 9),
        ).pack(anchor="w")

        self.user_area = tk.Frame(self.appbar, bg=theme.NAVY)
        self.user_name_label = tk.Label(
            self.user_area,
            text="",
            bg=theme.NAVY,
            fg="#e2e8f0",
            font=(theme.FONT_FAMILY, 10, "bold"),
        )
        self.user_name_label.pack(side="left")
        self.role_badge = tk.Label(
            self.user_area,
            text="",
            bg=theme.PRIMARY_LIGHT,
            fg=theme.PRIMARY_DARK,
            font=(theme.FONT_FAMILY, 8, "bold"),
            padx=8,
            pady=2,
        )
        self.role_badge.pack(side="left", padx=(10, 14))
        self.logout_button = tk.Button(
            self.user_area,
            text="Log out",
            command=self.logout_user,
            bg="#1e293b",
            fg="#ffffff",
            activebackground="#334155",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=12,
            pady=5,
            cursor="hand2",
            font=(theme.FONT_FAMILY, 9, "bold"),
        )
        self.logout_button.pack(side="left")
        self.user_area.pack_forget()

        self.statusbar = tk.Frame(self, bg=theme.STATUS_BAR_BG, height=30)
        self.statusbar.pack(fill="x", side="bottom")
        self.statusbar.pack_propagate(False)
        self.status_label = tk.Label(
            self.statusbar,
            text="Ready",
            bg=theme.STATUS_BAR_BG,
            fg=theme.TEXT_MUTED,
            anchor="w",
            font=(theme.FONT_FAMILY, 9),
            padx=16,
        )
        self.status_label.pack(fill="both", expand=True)

        self.content = ttk.Frame(self, style="TFrame")
        self.content.pack(fill="both", expand=True)

    def refresh_chrome(self) -> None:
        if self.current_user is None:
            self.user_area.pack_forget()
            return

        if not self.user_area.winfo_manager():
            self.user_area.pack(side="right", padx=22)

        user = self.current_user
        self.user_name_label.configure(text=user.full_name)
        self.role_badge.configure(text=user.role.upper())
        if user.role == ROLE_ADMIN:
            badge_bg, badge_fg = theme.PRIMARY_LIGHT, theme.PRIMARY_DARK
        elif user.role == ROLE_DRIVER:
            badge_bg, badge_fg = theme.SUCCESS_LIGHT, theme.SUCCESS
        else:
            badge_bg, badge_fg = "#e0f2fe", "#0369a1"
        self.role_badge.configure(bg=badge_bg, fg=badge_fg)

    def set_status(self, message: str, kind: str = "info", timeout: int = 5000) -> None:
        background, foreground = STATUS_KINDS.get(kind, STATUS_KINDS["info"])
        self.statusbar.configure(bg=background)
        self.status_label.configure(text=message, bg=background, fg=foreground)
        if self._status_job is not None:
            self.after_cancel(self._status_job)
            self._status_job = None
        if timeout:
            self._status_job = self.after(timeout, self._reset_status)

    def _reset_status(self) -> None:
        self._status_job = None
        self.statusbar.configure(bg=theme.STATUS_BAR_BG)
        self.status_label.configure(
            text="Ready",
            bg=theme.STATUS_BAR_BG,
            fg=theme.TEXT_MUTED,
        )

    def set_escape_action(self, callback) -> None:
        if self._escape_binding is not None:
            self.unbind("<Escape>", self._escape_binding)
            self._escape_binding = None
        if callback is not None:
            self._escape_binding = self.bind("<Escape>", lambda _event: callback())

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    def _show_frame(self, frame_cls):
        self.set_escape_action(None)
        if self.current_frame is not None:
            self.current_frame.destroy()

        self.current_frame = frame_cls(self, self.content)
        self.current_frame.pack(fill="both", expand=True, padx=24, pady=18)
        self._apply_cursors(self.current_frame)
        self.refresh_chrome()

    @classmethod
    def _apply_cursors(cls, widget) -> None:
        for child in widget.winfo_children():
            if isinstance(child, ttk.Button):
                child.configure(cursor="hand2")
            cls._apply_cursors(child)

    def show_login(self):
        from app.ui.login_view import LoginView

        self._show_frame(LoginView)

    def show_register(self):
        from app.ui.register_view import RegisterView

        self._show_frame(RegisterView)

    def show_dashboard(self):
        from app.ui.dashboard_view import DashboardView

        self._show_frame(DashboardView)

    def show_booking_form(self):
        from app.ui.booking_form_view import BookingFormView

        self._show_frame(BookingFormView)

    def show_booking_list(self):
        from app.ui.booking_list_view import BookingListView

        self._show_frame(BookingListView)

    def show_admin_panel(self):
        from app.ui.admin_view import AdminView

        self._show_frame(AdminView)

    def show_driver_trips(self):
        from app.ui.driver_trips_view import DriverTripsView

        self._show_frame(DriverTripsView)

    def login_user(self, user):
        self.current_user = user
        self.show_dashboard()
        self.set_status(f"Signed in as {user.full_name}.", "success")

    def logout_user(self):
        self.current_user = None
        self.show_login()
        self.set_status("You have been signed out.", "info")
