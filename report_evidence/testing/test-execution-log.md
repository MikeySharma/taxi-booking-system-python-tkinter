# Test Execution Log

## Environment

- OS: Linux 7.0.0-44-generic x86_64
- Python: 3.14.4 (uv-managed)
- uv: 0.12.16
- Date of execution: 2026-12-06

## Command Used

```bash
uv run -m unittest discover -s tests -v
```

## Summary

- Total test cases executed: 15
- Passed: 15
- Failed: 0
- Duration: 0.231 seconds
- Notes: All automated tests passed. The tests use temporary SQLite databases, so they do not modify the demonstration database.

## Test Results

| # | Test case | Module | Result |
|--:|-----------|--------|--------|
| 1 | `test_create_driver` | Authentication | Pass |
| 2 | `test_duplicate_email_rejected` | Authentication | Pass |
| 3 | `test_register_and_login_success` | Authentication | Pass |
| 4 | `test_wrong_password_fails` | Authentication | Pass |
| 5 | `test_create_and_cancel_booking` | Booking lifecycle | Pass |
| 6 | `test_driver_overlap_prevented_on_assignment` | Driver assignment | Pass |
| 7 | `test_non_owner_cannot_cancel_booking` | Booking authorisation | Pass |
| 8 | `test_update_pending_booking` | Booking lifecycle | Pass |
| 9 | `test_invalid_distance` | Fare calculation | Pass |
| 10 | `test_premium_fare` | Fare calculation | Pass |
| 11 | `test_standard_fare` | Fare calculation | Pass |
| 12 | `test_booking_validation` | Validation | Pass |
| 13 | `test_registration_requires_address` | Validation | Pass |
| 14 | `test_valid_email` | Validation | Pass |
| 15 | `test_valid_phone` | Validation | Pass |

## Unit Test Output

```text
test_create_driver (test_auth_service.TestAuthService.test_create_driver) ... ok
test_duplicate_email_rejected (test_auth_service.TestAuthService.test_duplicate_email_rejected) ... ok
test_register_and_login_success (test_auth_service.TestAuthService.test_register_and_login_success) ... ok
test_wrong_password_fails (test_auth_service.TestAuthService.test_wrong_password_fails) ... ok
test_create_and_cancel_booking (test_booking_service.TestBookingService.test_create_and_cancel_booking) ... ok
test_driver_overlap_prevented_on_assignment (test_booking_service.TestBookingService.test_driver_overlap_prevented_on_assignment) ... ok
test_non_owner_cannot_cancel_booking (test_booking_service.TestBookingService.test_non_owner_cannot_cancel_booking) ... ok
test_update_pending_booking (test_booking_service.TestBookingService.test_update_pending_booking) ... ok
test_invalid_distance (test_fare_service.TestFareService.test_invalid_distance) ... ok
test_premium_fare (test_fare_service.TestFareService.test_premium_fare) ... ok
test_standard_fare (test_fare_service.TestFareService.test_standard_fare) ... ok
test_booking_validation (test_validation.TestValidationService.test_booking_validation) ... ok
test_registration_requires_address (test_validation.TestValidationService.test_registration_requires_address) ... ok
test_valid_email (test_validation.TestValidationService.test_valid_email) ... ok
test_valid_phone (test_validation.TestValidationService.test_valid_phone) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.231s

OK
```
