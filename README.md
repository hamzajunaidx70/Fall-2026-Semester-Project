# Store Inventory Management System

## Summary

A command-line and graphical application for managing store stock. Users can
add, view, search, update, and delete products, and identify items running low.

## Features

- Add, update, and delete products
- Search products by name or ID
- Track quantity and price
- Low-stock report (default threshold: 5 units)
- Persist inventory in a SQLite database

## Technology

- Python 3.10+
- SQLite and Tkinter (Python standard library; no extra packages required)

## Run the console version

```powershell
python inventory.py
```

The application creates `inventory.db` in the current directory by default.
To use a different database file:

```powershell
python inventory.py --db path\to\inventory.db
```

## Run the graphical version

```powershell
python gui.py
```

The GUI uses the same `inventory.db` database by default. To choose another
database, run:

```powershell
python gui.py --db path\to\inventory.db
```

Select a row in the table to load it into the form before updating or deleting.
The low-stock report defaults to a threshold of 5 units; edit the threshold
field to change it.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Tkinter must be installed with Python to run the graphical version.

## Group Details

| Name | Roll Number | Role |
|------|-------------|------|
| Syed hamza junaid | F23BRIN1E02085 | Group Leader |
| Ahmad hassan | F23BRIN1E02057  | Member |
| Umair ashfaq | F23BRIN1E02080  | Member |


**Course:** ROBOTICS  
**Instructor:** Muzammil Ur Rehman  
**Semester:** Fall 2026 7TH 
