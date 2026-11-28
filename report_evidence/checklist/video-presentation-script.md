# Video Presentation Script (CIS093-1 Assessment 2)

## 1) Introduction (20–30s)
- “Hello, I’m Anand Thakur. This is my Taxi Booking System for CIS093-1.”
- “I’ll briefly show the system features, design approach, and testing evidence.”

## 2) System overview (30–45s)
- “The system has three roles: customer, driver, and admin.”
- “It is built with Python, Tkinter, and SQLite using layered architecture: UI, services, repositories, models, and database.”
- “A required text-based menu is also included and uses the same service layer.”

## 3) Customer workflow demo (60–90s)
- Log in as customer (`alice@student.local`).
- Show dashboard summary cards.
- Open **Create booking** and enter pickup, drop-off, date, time, distance, car type.
- Point out live fare estimate update.
- Submit booking and show success feedback in status bar.
- Open **My bookings**, use search/status filters, and show edit/cancel for pending booking.

## 4) Admin workflow demo (45–60s)
- Log in as admin (`admin@taxi.local`).
- Open **Admin panel** and explain booking table with status colours.
- Select a booking (selection marker `▶`), assign a driver, and update booking status.
- Mention overlap prevention for driver/date/time conflicts.

## 5) Driver workflow demo (30–45s)
- Log in as driver (`driver1@taxi.local`).
- Open assigned trips screen.
- Show summary cards and trip list updates after admin assignment.

## 6) CLI requirement demo (30–40s)
- Run: `uv run -m app.main --cli`.
- Show role login, booking/list actions, and note that it reuses the same business rules as GUI.

## 7) Design + computational thinking (30–45s)
- “I applied decomposition, pattern recognition, abstraction, and algorithm design.”
- “Examples: fare calculation algorithm, validation rules, and overlap-check algorithm in booking assignment.”

## 8) Testing evidence + close (20–30s)
- Mention automated tests: `15/15` passing.
- Mention manual test log and screenshots in report evidence.
- “Thank you for watching.”
