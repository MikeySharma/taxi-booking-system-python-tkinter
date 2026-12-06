# OOP Guide for the Taxi Booking System

This guide explains the project in the order you would present it in a viva.

## 1. How the project is layered

| Layer | Files | Job |
|---|---|---|
| UI | `app/ui/` | Tkinter screens and widgets |
| CLI | `app/cli.py` | Text-based menu required by the brief |
| Services | `app/services/` | Validation, fare rules, login, booking rules |
| Repositories | `app/repositories/` | All SQL queries |
| Models | `app/models/` | `User` and `Booking` data objects |
| Database | `app/db/` | SQLite connection, schema, seed data |

A customer booking follows this path:

```
BookingFormView.on_create_booking()
  -> BookingService.create_booking()
     -> ValidationService.validate_booking_fields()
     -> FareService.calculate_fare()
     -> BookingRepository.create_booking()
        -> Database.execute()  ->  SQLite
```

The UI never writes SQL. The repository never decides business rules. That separation is the main design idea.

## 2. The four OOP pillars in this project

### Encapsulation

**Meaning:** a class keeps its data and the methods that use that data together, and hides internal details.

**In this project:**
- `BaseRepository` stores the database connection in `self._db`. Subclasses do not create their own connections.
- SQL stays inside repository methods such as `UserRepository.find_by_email()` and `BookingRepository.list_by_user()`.
- `AuthService._hash_password()` and `_verify_password()` are internal helpers; the rest of the app only calls `register()` or `login()`.
- `DataTable` hides the Treeview, scrollbars, status tags, and empty-state handling behind `clear()`, `insert_row()`, and `finish()`.

**One-line answer:** "Each class owns its data and hides the details other classes should not touch."

### Abstraction

**Meaning:** expose a simple operation and hide the complicated steps behind it.

**In this project:**
- `BaseRepository.get_by_id()` gives every repository one simple lookup method. The subclass only supplies `_map_row()`.
- `BookingService.create_booking()` hides four steps: validate, calculate fare, insert the row, return a `Booking`.
- `AppWindow.show_booking_form()` hides view creation and navigation from the rest of the UI.

**One-line answer:** "Callers ask for `get_by_id()` or `create_booking()` and do not need to know the SQL or Tkinter steps inside."

### Inheritance

**Meaning:** a child class reuses behaviour from a parent class.

**In this project:**
- `UserRepository` and `BookingRepository` inherit from `BaseRepository`.
- `BaseRepository` provides `__init__()` and `get_by_id()`; the child classes add their own queries and `_map_row()`.
- UI views inherit from `ttk.Frame`, and tests inherit from `unittest.TestCase`.

**One-line answer:** "The two repositories extend `BaseRepository`, so they reuse the connection setup and lookup method."

### Polymorphism

**Meaning:** the same method call can behave differently depending on the object that receives it.

**In this project:**
- `BaseRepository.get_by_id()` calls `self._map_row(row)`.
- When `self` is a `UserRepository`, `_map_row()` returns a `User`.
- When `self` is a `BookingRepository`, `_map_row()` returns a `Booking`.
- The caller uses the same line, `repository.get_by_id(1)`, but gets the correct model for that repository.

```python
# app/repositories/base.py
def get_by_id(self, record_id: int):
    row = self._db.fetch_one(
        f"SELECT * FROM {self.table_name} WHERE id = ?",
        (record_id,),
    )
    return self._map_row(row) if row else None

# app/repositories/user_repository.py
def _map_row(self, row) -> User:
    return User.from_row(row)

# app/repositories/booking_repository.py
def _map_row(self, row) -> Booking:
    return Booking.from_row(row)
```

**One-line answer:** "`get_by_id()` is inherited once, but `_map_row()` runs the version belonging to the actual repository object."

## 3. Where to point during a demo

1. **Customer books a taxi:** `app/ui/booking_form_view.py` calls `BookingService.create_booking()`.
2. **Validation and fare:** `app/services/validation_service.py` and `app/services/fare_service.py`.
3. **SQL:** `app/repositories/booking_repository.py`.
4. **Admin assigns a driver:** `app/ui/admin_view.py` calls `BookingService.assign_driver()`; overlap checking is in `BookingRepository.has_driver_overlap()`.
5. **Driver sees trips:** `app/ui/driver_trips_view.py` calls `BookingService.get_driver_bookings()`.
6. **Text menu:** `uv run -m app.main --cli`.

## 4. Likely viva questions

**Why use layers?**  
So the UI, business rules, and SQL can change independently. The same services also support both the GUI and CLI.

**Where is encapsulation?**  
`BaseRepository._db`, the `_map_row()` helper, and the private password helpers in `AuthService`. Python uses the underscore as a convention, not a hard access lock.

**Where is abstraction?**  
`get_by_id()` and `create_booking()` expose one operation while hiding the query and rule steps.

**Where is inheritance?**  
`UserRepository` and `BookingRepository` extend `BaseRepository`; views extend `ttk.Frame`.

**Where is polymorphism?**  
`BaseRepository.get_by_id()` calls `self._map_row()`, and the runtime object decides whether a `User` or a `Booking` is created.

**Why not put SQL in the UI?**  
It would duplicate queries, mix concerns, and make testing harder.

**What is the main limitation?**  
Overlap detection compares exact date and time slots, not full trip durations. The report explains this trade-off.

## 5. Thirty-second summary

"The system is a layered Python application. Tkinter and the CLI call services, services apply validation and fare rules, repositories run parameterised SQL, and models carry data. The four OOP pillars are visible in the repository layer: `BaseRepository` encapsulates the connection, provides an abstract row-mapping step, is inherited by two repositories, and uses polymorphism so `get_by_id()` returns the correct model for each one."
