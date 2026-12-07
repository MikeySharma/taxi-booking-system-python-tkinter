# Taxi Booking System

A desktop taxi booking application built with **Python**, **Tkinter**, and **SQLite**.

## Overview

The system supports three roles:
- **Customer**: register, login, create/edit/cancel bookings
- **Admin**: view all bookings, assign drivers, update booking status
- **Driver**: view assigned trips

It includes both:
- a **GUI** (`Tkinter`)
- a **CLI menu** (`--cli` mode)

Both interfaces reuse the same service layer.

## Tech Stack

- Python 3.14
- Tkinter
- SQLite
- unittest

## Project Structure

```text
app/
  main.py
  cli.py
  ui/
  services/
  repositories/
  models/
  db/
tests/
docs/
```

## Run

```bash
uv venv --python 3.14 .venv
uv run -m app.main
```

### Run CLI mode

```bash
uv run -m app.main --cli
```

## Demo Accounts

- Admin: `admin@taxi.local` / `Admin@123`
- Customer: `alice@student.local` / `Alice@123`
- Customer: `bob@student.local` / `Bob@12345`
- Driver: `driver1@taxi.local` / `Driver@123`
- Driver: `driver2@taxi.local` / `Driver@123`

## Tests

```bash
uv run -m unittest discover -s tests -v
```

## Additional Files

- Viva prep notes: `VIVA_README.md`
- OOP guide: `docs/OOP_GUIDE.md`
- Report source: `report/main.tex`
