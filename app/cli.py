from __future__ import annotations

from app.db.connection import Database, get_db
from app.db.seed import seed_admin, seed_sample_data
from app.models.booking import Booking
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
from app.services.fare_service import FareService
from app.utils.constants import BOOKING_STATUSES, CAR_TYPES, ROLE_ADMIN, ROLE_DRIVER, ROLE_USER
from app.utils.helpers import format_currency


class CliExit(Exception):
    """Raised when the user closes the text-based menu."""


class TaxiCLI:
    """Simple text-based menu for the Taxi Booking System.

    The CLI reuses the same service and repository layer as the Tkinter GUI so
    that validation, fare calculation, and driver-overlap rules stay consistent.
    """

    def __init__(self, database: Database):
        self.db = database
        self.user_repo = UserRepository(database)
        self.booking_repo = BookingRepository(database)
        self.auth_service = AuthService(self.user_repo)
        self.booking_service = BookingService(self.booking_repo, FareService(), self.user_repo)
        self.current_user: User | None = None

    def run(self) -> None:
        self._print_banner()
        while True:
            try:
                print("\nMain Menu")
                print("1. Login")
                print("2. Register as a customer")
                print("3. Exit")
                choice = self._ask("Select an option")

                if choice == "1":
                    self._login()
                elif choice == "2":
                    self._register()
                elif choice == "3":
                    print("Goodbye.")
                    return
                else:
                    print("Invalid option. Please choose 1, 2, or 3.")
            except CliExit:
                print("\nGoodbye.")
                return

    # ------------------------------------------------------------------
    # Input helpers
    # ------------------------------------------------------------------
    def _ask(self, prompt: str, default: str | None = None) -> str:
        suffix = f" [{default}]" if default is not None else ""
        try:
            value = input(f"{prompt}{suffix}: ").strip()
        except (EOFError, KeyboardInterrupt):
            raise CliExit from None
        if not value and default is not None:
            return default
        return value

    def _ask_int(self, prompt: str, default: int | None = None) -> int | None:
        raw = self._ask(prompt, default=str(default) if default is not None else None)
        try:
            return int(raw)
        except ValueError:
            print("Please enter a whole number.")
            return None

    def _choose(self, prompt: str, options: list[str], default_index: int = 0) -> str | None:
        print()
        for index, option in enumerate(options, start=1):
            print(f"  {index}. {option}")
        raw = self._ask(prompt, default=str(default_index + 1))
        try:
            selected = int(raw) - 1
        except ValueError:
            print("Please enter a number from the list.")
            return None
        if selected < 0 or selected >= len(options):
            print("Please choose a valid option from the list.")
            return None
        return options[selected]

    @staticmethod
    def _short(value: str, width: int) -> str:
        if len(value) <= width:
            return value
        if width <= 3:
            return value[:width]
        return value[: width - 3] + "..."

    # ------------------------------------------------------------------
    # Authentication
    # ------------------------------------------------------------------
    def _login(self) -> None:
        print("\nLogin")
        email = self._ask("Email")
        password = self._ask("Password")
        ok, message, user = self.auth_service.login(email, password)
        print(message)
        if not ok or user is None:
            return

        self.current_user = user
        print(f"Welcome, {user.full_name} ({user.role}).")
        self._dashboard()

    def _register(self) -> None:
        print("\nCustomer Registration")
        full_name = self._ask("Full name")
        address = self._ask("Address")
        phone = self._ask("Phone")
        email = self._ask("Email")
        password = self._ask("Password")
        confirm_password = self._ask("Confirm password")

        ok, message, _ = self.auth_service.register(
            full_name=full_name,
            address=address,
            phone=phone,
            email=email,
            password=password,
            confirm_password=confirm_password,
        )
        print(message)
        if ok:
            print("Registration complete. Please log in from the main menu.")

    # ------------------------------------------------------------------
    # Role dashboards
    # ------------------------------------------------------------------
    def _dashboard(self) -> None:
        while self.current_user is not None:
            user = self.current_user
            if user.role == ROLE_USER:
                self._customer_dashboard(user)
            elif user.role == ROLE_DRIVER:
                self._driver_dashboard(user)
            elif user.role == ROLE_ADMIN:
                self._admin_dashboard(user)
            else:
                print("Unknown role. Logging out.")
                self.current_user = None

    def _customer_dashboard(self, user: User) -> None:
        print(f"\nCustomer Dashboard - {user.full_name}")
        print("1. Create a booking")
        print("2. View, edit, or cancel my bookings")
        print("3. Logout")
        choice = self._ask("Select an option")

        if choice == "1":
            self._create_booking(user)
        elif choice == "2":
            self._manage_customer_bookings(user)
        elif choice == "3":
            self.current_user = None
            print("Logged out.")
        else:
            print("Invalid option. Please choose 1, 2, or 3.")

    def _driver_dashboard(self, user: User) -> None:
        print(f"\nDriver Dashboard - {user.full_name}")
        print("1. View my assigned trips")
        print("2. Logout")
        choice = self._ask("Select an option")

        if choice == "1":
            bookings = self.booking_service.get_driver_bookings(user.id)
            if not bookings:
                print("You have no assigned trips.")
            else:
                self._print_bookings(bookings)
        elif choice == "2":
            self.current_user = None
            print("Logged out.")
        else:
            print("Invalid option. Please choose 1 or 2.")

    def _admin_dashboard(self, user: User) -> None:
        print(f"\nAdmin Dashboard - {user.full_name}")
        print("1. View all bookings")
        print("2. Assign a driver to a booking")
        print("3. Update a booking status")
        print("4. Logout")
        choice = self._ask("Select an option")

        if choice == "1":
            bookings = self.booking_service.get_all_bookings()
            if not bookings:
                print("No bookings found.")
            else:
                self._print_bookings(bookings)
        elif choice == "2":
            self._assign_driver()
        elif choice == "3":
            self._update_booking_status()
        elif choice == "4":
            self.current_user = None
            print("Logged out.")
        else:
            print("Invalid option. Please choose 1, 2, 3, or 4.")

    # ------------------------------------------------------------------
    # Customer actions
    # ------------------------------------------------------------------
    def _create_booking(self, user: User) -> None:
        print("\nCreate Booking")
        pickup_location = self._ask("Pickup location")
        dropoff_location = self._ask("Drop-off location")
        scheduled_date = self._ask("Date (YYYY-MM-DD)")
        scheduled_time = self._ask("Time (HH:MM)")
        distance_text = self._ask("Distance in km")
        car_type = self._choose("Car type", CAR_TYPES)
        if car_type is None:
            print("Booking cancelled.")
            return

        ok, message, booking = self.booking_service.create_booking(
            user_id=user.id,
            pickup_location=pickup_location,
            dropoff_location=dropoff_location,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            distance_text=distance_text,
            car_type=car_type,
        )
        print(message)
        if ok and booking is not None:
            print(f"Booking #{booking.id} created. Estimated fare: {format_currency(booking.fare_amount)}")

    def _manage_customer_bookings(self, user: User) -> None:
        bookings = self.booking_service.get_user_bookings(user.id)
        if not bookings:
            print("You have no bookings yet.")
            return

        self._print_bookings(bookings)
        booking_id = self._ask_int("Booking ID to manage (0 to go back)", default=0)
        if not booking_id:
            return

        booking = next((item for item in bookings if item.id == booking_id), None)
        if booking is None:
            print("Booking not found in your list.")
            return

        print(f"\nSelected booking #{booking.id} ({booking.booking_status})")
        print("1. Edit booking")
        print("2. Cancel booking")
        print("0. Back")
        choice = self._ask("Select an option", default="0")

        if choice == "1":
            self._edit_booking(user, booking)
        elif choice == "2":
            ok, message = self.booking_service.cancel_booking(user.id, booking.id)
            print(message)
        elif choice == "0":
            return
        else:
            print("Invalid option.")

    def _edit_booking(self, user: User, booking: Booking) -> None:
        print(f"\nEdit Booking #{booking.id}")
        pickup_location = self._ask("Pickup location", default=booking.pickup_location)
        dropoff_location = self._ask("Drop-off location", default=booking.dropoff_location)
        scheduled_date = self._ask("Date (YYYY-MM-DD)", default=booking.scheduled_date)
        scheduled_time = self._ask("Time (HH:MM)", default=booking.scheduled_time)
        distance_text = self._ask("Distance in km", default=str(booking.distance_km))
        default_car_index = CAR_TYPES.index(booking.car_type) if booking.car_type in CAR_TYPES else 0
        car_type = self._choose("Car type", CAR_TYPES, default_index=default_car_index)
        if car_type is None:
            print("Edit cancelled.")
            return

        ok, message, _ = self.booking_service.update_booking(
            user_id=user.id,
            booking_id=booking.id,
            pickup_location=pickup_location,
            dropoff_location=dropoff_location,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            distance_text=distance_text,
            car_type=car_type,
        )
        print(message)

    # ------------------------------------------------------------------
    # Admin actions
    # ------------------------------------------------------------------
    def _assign_driver(self) -> None:
        bookings = self.booking_service.get_all_bookings()
        if not bookings:
            print("No bookings found.")
            return

        self._print_bookings(bookings)
        booking_id = self._ask_int("Booking ID to assign (0 to go back)", default=0)
        if not booking_id:
            return

        booking = next((item for item in bookings if item.id == booking_id), None)
        if booking is None:
            print("Booking not found.")
            return

        drivers = self.user_repo.list_drivers()
        if not drivers:
            print("No driver accounts found.")
            return

        driver_labels = [f"{driver.full_name} <{driver.email}>" for driver in drivers]
        selected_label = self._choose("Select a driver", driver_labels)
        if selected_label is None:
            print("Assignment cancelled.")
            return
        selected_index = driver_labels.index(selected_label)
        driver = drivers[selected_index]

        ok, message = self.booking_service.assign_driver(booking.id, driver.id)
        print(message)

    def _update_booking_status(self) -> None:
        bookings = self.booking_service.get_all_bookings()
        if not bookings:
            print("No bookings found.")
            return

        self._print_bookings(bookings)
        booking_id = self._ask_int("Booking ID to update (0 to go back)", default=0)
        if not booking_id:
            return

        booking = next((item for item in bookings if item.id == booking_id), None)
        if booking is None:
            print("Booking not found.")
            return

        default_status_index = (
            BOOKING_STATUSES.index(booking.booking_status)
            if booking.booking_status in BOOKING_STATUSES
            else 0
        )
        status = self._choose("New status", BOOKING_STATUSES, default_index=default_status_index)
        if status is None:
            print("Status update cancelled.")
            return

        ok, message = self.booking_service.admin_update_status(booking.id, status)
        print(message)

    # ------------------------------------------------------------------
    # Display
    # ------------------------------------------------------------------
    def _print_bookings(self, bookings: list[Booking]) -> None:
        print()
        print(
            f"{'ID':>4}  {'Customer':<18}  {'Route':<36}  {'Date':<10}  "
            f"{'Time':<5}  {'Car':<8}  {'Fare':>9}  {'Status':<10}  Driver"
        )
        print("-" * 132)
        for booking in bookings:
            customer = self._short(booking.user_name or f"user#{booking.user_id}", 18)
            route = self._short(
                f"{booking.pickup_location} -> {booking.dropoff_location}",
                36,
            )
            driver = self._short(booking.driver_name or "-", 18)
            print(
                f"{booking.id:>4}  {customer:<18}  {route:<36}  "
                f"{booking.scheduled_date:<10}  {booking.scheduled_time:<5}  "
                f"{booking.car_type:<8}  {format_currency(booking.fare_amount):>9}  "
                f"{booking.booking_status:<10}  {driver}"
            )
        print()

    @staticmethod
    def _print_banner() -> None:
        print("=" * 60)
        print(" Taxi Booking System - Text-Based Menu")
        print(" CIS093-1 Mathematics and Concepts for Computational Thinking")
        print("=" * 60)
        print("Demo accounts:")
        print("  Customer: alice@student.local / Alice@123")
        print("  Driver:   driver1@taxi.local / Driver@123")
        print("  Admin:    admin@taxi.local / Admin@123")


def run_cli(database: Database | None = None) -> None:
    db = database or get_db()
    db.init_schema()
    seed_admin(db)
    seed_sample_data(db)
    TaxiCLI(db).run()


if __name__ == "__main__":
    run_cli()
