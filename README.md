# Store Inventory Management System

## Summary

A command-line application for managing store stock. Users can add, view,
search, update, and delete products, and identify items running low.

## Features

- Add, update, and delete products
- Search products by name or ID
- Track quantity and price
- Low-stock report (default threshold: 5 units)
- Persist inventory in a SQLite database

## Technology

- Python 3.10+
- SQLite (Python standard library; no extra packages required)

## Run

```powershell
python inventory.py
```

The application creates `inventory.db` in the current directory by default.
To use a different database file:

```powershell
python inventory.py --db path\to\inventory.db
```

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Group Details

| Name | Roll Number | Role |
|------|-------------|------|
| Syed hamza junaid | F23BRIN1E02085 | Group Leader |
| Ahmed hassan | F23BRIN1E02057  | Member |
| Umair ashfaq | F23BRIN1E02080  | Member |

**Course:** ROBOTICS  
**Instructor:** Muzammil Ur Rehman  
**Semester:** Fall 2026 7TH 
