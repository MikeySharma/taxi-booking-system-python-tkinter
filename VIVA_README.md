# Taxi Booking System — Viva Survival README

This file is only for viva prep. It is separate from the project README.

---

## 0) 60-Second Project Pitch

“This is a desktop Taxi Booking System in Python using Tkinter and SQLite. It supports three roles: customer, admin, and driver. The design is layered: UI/CLI call services, services apply rules, repositories run SQL, and models carry data. I focused on OOP by using repository inheritance, service encapsulation, and runtime polymorphism in row-to-model mapping. The same service layer powers both GUI and CLI, so behavior stays consistent. I tested core logic with unit tests and all tests are passing.”

---

## 1) OOP Map (what to point at quickly)

### Encapsulation
- `app/services/auth_service.py`
  - `_hash_password()` and `_verify_password()` hide password internals.
- `app/repositories/base.py`
  - `_db` is stored inside repository objects; callers don’t manage SQL connections.

### Abstraction
- `app/services/booking_service.py`
  - `create_booking()` hides validation + fare calculation + DB insert behind one method.

### Inheritance
- `app/repositories/user_repository.py` and `app/repositories/booking_repository.py`
  - Both extend `BaseRepository`.

### Polymorphism
- `BaseRepository.get_by_id()` calls `self._map_row(row)`.
- At runtime:
  - `UserRepository._map_row()` -> `User`
  - `BookingRepository._map_row()` -> `Booking`

---

## 2) Architecture You Can Draw in Viva

```text
[Tkinter Views]   [CLI]
      \            /
       \          /
        [Service Layer]
   (Auth, Booking, Fare, Validation)
               |
       [Repository Layer]
      (UserRepo, BookingRepo)
               |
           [SQLite DB]
```

Key line to say: **“UI never writes SQL directly; repositories never decide UI behavior.”**

---

## 3) High-Probability Viva Questions (OOP-heavy)

1. Why did you use classes instead of writing everything in one file?
2. Show one clear example of encapsulation in your code.
3. Explain abstraction with a real method from your project.
4. Where exactly is inheritance used and why is it useful here?
5. How does polymorphism appear in your repository layer?
6. Why is layered architecture better than putting SQL inside UI handlers?
7. How do you ensure both GUI and CLI follow identical business rules?
8. What security practice did you apply for passwords?
9. How do you prevent driver double-booking?
10. What is one limitation in your current design?
11. How does your testing strategy support your OOP design?
12. If asked to scale this, what would you refactor first?

---

## 4) Model Answers (short, examiner-friendly)

### Q: Where is polymorphism?
“`BaseRepository.get_by_id()` is written once, but it calls `_map_row()` implemented by each subclass. So the same method call returns a `User` in `UserRepository` and a `Booking` in `BookingRepository`.”

### Q: Where is encapsulation?
“Password hashing details are encapsulated inside `AuthService` private helper methods, and DB access is encapsulated inside repository classes.”

### Q: Why layered design?
“It reduces coupling, avoids SQL duplication in UI, and lets me test business rules without starting the GUI.”

### Q: Main limitation?
“Overlap prevention checks same date and time slot, not full trip duration windows.”

---

## 5) Demo Plan (5–7 minutes total)

## Step A — Customer journey
1. Login: `alice@student.local / Alice@123`
2. Open booking form and create a ride.
3. Show live fare update (distance/car type changes).
4. Open booking list and edit/cancel a pending booking.

## Step B — Admin journey
1. Login: `admin@taxi.local / Admin@123`
2. Open admin panel.
3. Select booking -> assign driver.
4. Update booking status.

## Step C — Driver journey
1. Login: `driver1@taxi.local / Driver@123`
2. Show assigned trips screen.

## Step D — CLI requirement
Run:
```bash
uv run -m app.main --cli
```
Say: “This CLI reuses the same service layer as GUI, so business logic stays consistent.”

---

## 6) Tough Follow-up Questions (prepare these)

### “Why not direct SQL in views?”
Because it mixes UI and persistence concerns, makes testing harder, and duplicates query logic.

### “How does your code enforce role-based behavior?”
Role checks in service/UI flow and separate dashboards/actions for user/admin/driver.

### “How do you keep data safe from bad input?”
Validation in `ValidationService`, parameterized SQL in repositories, and DB constraints in schema.

### “Could your design support a web API later?”
Yes. Service/repository layers are already separate; only UI layer changes.

---

## 7) Pre-Viva Checklist (night before)

- [ ] Run tests: `uv run -m unittest discover -s tests -v`
- [ ] Launch GUI once and verify logins for all three roles
- [ ] Run CLI once and confirm menu works
- [ ] Keep one “overlap blocked” example ready to show
- [ ] Practice 60-second pitch 3 times

---

## 8) Emergency One-Liners (if stuck during viva)

- “I separated concerns so each layer has one responsibility.”
- “Business rules are centralized in services and reused by both interfaces.”
- “Repository inheritance removed duplicate DB code.”
- “Polymorphism appears in row mapping via `_map_row()` overrides.”
- “My main trade-off is simplified overlap logic for coursework scope.”

