# Personal Expense Tracker

**Name:** [Basit Ali]
**Registration No:** CX-INT-2026-PY-0160
**Project:** CloudExify Python Internship — Month 1, Project 1

## Description
A command-line Python application to track daily personal expenses.
Every expense is automatically stamped with the date **and time** it was
added, and all data is saved in a JSON file (`expense_data.json`) so
nothing is lost between sessions. Besides the core requirements, this
version also includes several bonus features from the project guide:
monthly budgeting with warnings, sorting, CSV export, an editable entry
system, and a monthly spending report.

## How to Run
1. Make sure Python 3 is installed.
2. (Optional, for colored output) install colorama:
   ```
   pip install colorama
   ```
   The app works fine without it too — colors are just a nice extra.
3. Open a terminal in this folder and run:
   ```
   python expense_tracker.py
   ```
4. Follow the on-screen menu (options 1–11).

## Features Implemented

### Core Features
- Add Expense — description, amount (validated), category, auto date & time
- View All Expenses — formatted table (ID, Date, Time, Title, Category, Amount) with running total
- Category Summary — totals, percentages, and a simple visual bar
- Filter by Category — view only expenses from one category
- Delete Expense — with confirmation before removing
- Data automatically saved to `expense_data.json` after every action

### Bonus Features (from Project Guide, Section 8)
- **Date & time on every expense** — captured automatically using `datetime`, shown in the table and in CSV exports
- **Monthly budget & warning** — set a budget, get warned if this month's spending goes over it
- **Export to CSV** — saves all expenses (with time included) to `expenses_export.csv` for use in Excel/Sheets
- **Sort expenses** — by amount (highest first) or by date (newest first)
- **Edit an expense** — update the title, amount, or category of any entry
- **Colored terminal output** — via the `colorama` library (works fine even if it isn't installed)
- **Monthly statistics** — a report showing spending per month and the highest-spending month

## Screenshots
See the `screenshots/` folder:
- `main_menu.png` — the main menu
- `expense_list.png` — expense list with 5+ entries

## Notes
Data is stored in JSON rather than a plain comma-separated text file so
that expense descriptions containing commas don't break the data format.
