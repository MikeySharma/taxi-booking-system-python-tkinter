# Manual and End-to-End Test Cases

Execution date: 2026-12-06

The automated service-layer tests are recorded in `test-execution-log.md`. The
cases below cover the user-facing workflows and are supported by the automated
tests and the captured CLI/GUI evidence. The matching screenshots are in
`report_evidence/screenshots/`; see `screenshots/README.md` for the mapping.

| TC ID | Module | Scenario | Input Data | Expected Result | Actual Result | Status | Evidence |
|------:|--------|----------|------------|-----------------|---------------|--------|----------|
| TC-01 | Auth | Customer registration success | Valid name, address, phone, email, matching passwords | Account is created and login is possible | Registration succeeded; the new account could log in | Pass | `report_evidence/screenshots/01-login-register/02-register-screen.png`; `report_evidence/screenshots/01-login-register/03-login-success.png`; `report/assets/ui/register_screen.png`; `test_register_and_login_success` |
| TC-02 | Auth | Registration validation failure | Missing address | Validation message is shown and account is not created | "Address is required." returned | Pass | `report_evidence/screenshots/05-validation-errors/01-register-error.png`; `test_registration_requires_address` |
| TC-03 | Auth | Login failure | Correct email, wrong password | Login denied with an error | "Invalid password." returned | Pass | `report_evidence/screenshots/05-validation-errors/03-login-error.png`; `test_wrong_password_fails` |
| TC-04 | Customer booking | Create booking success | Pickup, drop-off, valid date/time, distance, car type | Booking is saved with pending status and calculated fare | Booking created; fare calculated and shown | Pass | `report_evidence/screenshots/02-customer-booking/01-booking-form-with-fare.png`; `report_evidence/screenshots/05-validation-errors/02-booking-error.png`; `report/assets/ui/customer_booking_form.png`; `test_create_and_cancel_booking` |
| TC-05 | Customer booking | Edit pending booking | Updated pickup/drop-off/date/time/distance/car type | Booking details are updated | Booking updated successfully | Pass | `report_evidence/screenshots/02-customer-booking/03-edit-dialog.png`; `test_update_pending_booking` |
| TC-06 | Customer booking | Cancel pending booking | Select a pending booking and cancel | Status becomes cancelled | Booking cancelled successfully | Pass | `report_evidence/screenshots/02-customer-booking/04-cancel-result.png`; `test_create_and_cancel_booking` |
| TC-07 | Admin | Assign driver success | Booking 5 plus Driver 2 | Driver is assigned and shown on the booking | Driver assigned successfully | Pass | `report_evidence/screenshots/03-admin-driver-assignment/02-assignment-success.png`; `report/assets/ui/admin_panel.png`; `report_evidence/testing/cli-smoke-test.txt` |
| TC-08 | Admin | Prevent driver overlap | Second booking for the same driver, date, and time | Assignment is blocked with an overlap message | Overlap error returned; assignment blocked | Pass | `report_evidence/screenshots/03-admin-driver-assignment/04-overlap-error.png`; `test_driver_overlap_prevented_on_assignment` |
| TC-09 | Driver | View assigned trips | Login as a driver with assigned bookings | Assigned trips are listed | Assigned trips displayed with customer, route, date, time, fare, and status | Pass | `report_evidence/screenshots/04-driver-trips/02-assigned-trips.png`; `report/assets/ui/driver_trips.png`; `report_evidence/testing/cli-smoke-test.txt` |
| TC-10 | Admin | Update booking status | Select a booking and a new status | Booking status is updated | Status updated successfully | Pass | `report_evidence/screenshots/03-admin-driver-assignment/03-status-update.png`; `report/assets/ui/admin_panel.png`; `report_evidence/testing/cli-smoke-test.txt` |
| TC-11 | CLI | Text-based menu login and booking | Login as customer; create a booking through the menu | Menu accepts input and creates the booking | Booking #5 created with estimated fare | Pass | `report_evidence/testing/cli-smoke-test.txt` |
