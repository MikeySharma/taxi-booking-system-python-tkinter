from __future__ import annotations

import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from app.db.connection import Database
from app.repositories.booking_repository import BookingRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
from app.services.fare_service import FareService


class TestBookingService(unittest.TestCase):
    @staticmethod
    def _future_date(days: int) -> str:
        return (date.today() + timedelta(days=days)).isoformat()

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "booking_test.db"
        self.db = Database(self.db_path)
        self.db.init_schema()

        self.user_repo = UserRepository(self.db)
        self.booking_repo = BookingRepository(self.db)

        self.auth = AuthService(self.user_repo)
        self.booking_service = BookingService(self.booking_repo, FareService(), self.user_repo)

        _, _, self.user1 = self.auth.register(
            "User One",
            "Address 1",
            "1234567890",
            "user1@example.com",
            "secret123",
            "secret123",
        )
        _, _, self.user2 = self.auth.register(
            "User Two",
            "Address 2",
            "1234567891",
            "user2@example.com",
            "secret123",
            "secret123",
        )
        self.driver = self.auth.create_driver(
            "Driver One",
            "Stand A",
            "9800000001",
            "driver@example.com",
            "Driver@123",
        )

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_create_and_cancel_booking(self):
        ok, _, booking = self.booking_service.create_booking(
            self.user1.id,
            "Campus",
            "Airport",
            self._future_date(1),
            "10:00",
            "10",
            "Standard",
        )
        self.assertTrue(ok)
        self.assertIsNotNone(booking)

        ok, _ = self.booking_service.cancel_booking(self.user1.id, booking.id)
        self.assertTrue(ok)

    def test_non_owner_cannot_cancel_booking(self):
        ok, _, booking = self.booking_service.create_booking(
            self.user1.id,
            "Campus",
            "Airport",
            self._future_date(1),
            "11:00",
            "8",
            "Standard",
        )
        self.assertTrue(ok)

        ok, msg = self.booking_service.cancel_booking(self.user2.id, booking.id)
        self.assertFalse(ok)
        self.assertIn("cannot cancel", msg.lower())

    def test_update_pending_booking(self):
        original_date = self._future_date(2)
        updated_date = self._future_date(3)

        ok, _, booking = self.booking_service.create_booking(
            self.user1.id,
            "Campus",
            "Airport",
            original_date,
            "08:00",
            "8",
            "Standard",
        )
        self.assertTrue(ok)

        ok, _, updated = self.booking_service.update_booking(
            self.user1.id,
            booking.id,
            "Campus",
            "City Center",
            updated_date,
            "09:00",
            "12",
            "Premium",
        )
        self.assertTrue(ok)
        self.assertIsNotNone(updated)
        self.assertEqual(updated.dropoff_location, "City Center")
        self.assertEqual(updated.car_type, "Premium")

    def test_driver_overlap_prevented_on_assignment(self):
        booking_date = self._future_date(4)

        ok1, _, booking1 = self.booking_service.create_booking(
            self.user1.id,
            "Campus",
            "Airport",
            booking_date,
            "10:00",
            "7",
            "Standard",
        )
        ok2, _, booking2 = self.booking_service.create_booking(
            self.user2.id,
            "Mall",
            "Hospital",
            booking_date,
            "10:00",
            "5",
            "Standard",
        )
        self.assertTrue(ok1)
        self.assertTrue(ok2)

        ok, _ = self.booking_service.assign_driver(booking1.id, self.driver.id)
        self.assertTrue(ok)

        ok, msg = self.booking_service.assign_driver(booking2.id, self.driver.id)
        self.assertFalse(ok)
        self.assertIn("same date and time", msg.lower())

    def test_cannot_assign_driver_to_completed_booking(self):
        booking_date = self._future_date(5)

        ok, _, booking = self.booking_service.create_booking(
            self.user1.id,
            "Campus",
            "Airport",
            booking_date,
            "10:00",
            "6",
            "Standard",
        )
        self.assertTrue(ok)
        self.assertIsNotNone(booking)

        assigned, _ = self.booking_service.assign_driver(booking.id, self.driver.id)
        self.assertTrue(assigned)

        updated, _ = self.booking_service.admin_update_status(booking.id, "confirmed")
        self.assertTrue(updated)

        updated, _ = self.booking_service.admin_update_status(booking.id, "completed")
        self.assertTrue(updated)

        assign_ok, msg = self.booking_service.assign_driver(booking.id, self.driver.id)
        self.assertFalse(assign_ok)
        self.assertIn("completed booking", msg.lower())

    def test_cannot_confirm_without_assigned_driver(self):
        ok, _, booking = self.booking_service.create_booking(
            self.user1.id,
            "Campus",
            "Airport",
            self._future_date(2),
            "10:00",
            "6",
            "Standard",
        )
        self.assertTrue(ok)
        self.assertIsNotNone(booking)

        status_ok, msg = self.booking_service.admin_update_status(booking.id, "confirmed")
        self.assertFalse(status_ok)
        self.assertIn("assign a driver", msg.lower())

    def test_invalid_status_transition_from_completed_to_pending(self):
        ok, _, booking = self.booking_service.create_booking(
            self.user1.id,
            "Campus",
            "Airport",
            self._future_date(3),
            "10:00",
            "6",
            "Standard",
        )
        self.assertTrue(ok)
        self.assertIsNotNone(booking)

        assigned, _ = self.booking_service.assign_driver(booking.id, self.driver.id)
        self.assertTrue(assigned)

        confirmed, _ = self.booking_service.admin_update_status(booking.id, "confirmed")
        self.assertTrue(confirmed)

        completed, _ = self.booking_service.admin_update_status(booking.id, "completed")
        self.assertTrue(completed)

        reverted, msg = self.booking_service.admin_update_status(booking.id, "pending")
        self.assertFalse(reverted)
        self.assertIn("invalid status transition", msg.lower())


if __name__ == "__main__":
    unittest.main()
