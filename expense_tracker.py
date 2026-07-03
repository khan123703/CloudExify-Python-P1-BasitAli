"""
CloudExify Python Internship - Month 1 - Project 1
Personal Expense Tracker (Command Line Application)

Author: [Basit Ali]
Registration No: CX-INT-2026-PY-0160

This program lets a user record daily expenses, review them in different
ways (full list, category-wise, sorted), edit or remove old entries, keep
a monthly budget check, and export everything to a CSV file for use in
Excel or Google Sheets. Data is stored in a JSON file so it survives
between runs.
"""

import json
import os
import csv
from datetime import datetime

# Try to use colorama for colored terminal output (Bonus feature).
# If it isn't installed, the app still works normally, just without color.
try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLOR_ENABLED = True
except ImportError:
    COLOR_ENABLED = False


DATA_FILE = "expense_data.json"
VALID_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Health", "Other"]


# -------------------------------------------------------------------
# Small helper to print colored text only when colorama is available
# -------------------------------------------------------------------
def colored(text, color=None):
    if COLOR_ENABLED and color:
        return f"{color}{text}{Style.RESET_ALL}"
    return text


# -------------------------------------------------------------------
# Data persistence: load and save expenses as JSON
# (JSON is used instead of plain comma-separated text so that
#  descriptions containing commas don't break the file format)
# -------------------------------------------------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"expenses": [], "next_id": 1, "monthly_budget": None}

    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, FileNotFoundError):
        return {"expenses": [], "next_id": 1, "monthly_budget": None}


def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=2)


# -------------------------------------------------------------------
# Feature 1: Record a new expense
# -------------------------------------------------------------------
def track_expense(data):
    print(colored("\n>> Add a New Expense", Fore.CYAN if COLOR_ENABLED else None))

    title = input("What did you spend on? : ").strip()
    while title == "":
        title = input("Description can't be empty, try again: ").strip()

    amount = ask_valid_amount("How much did you spend (PKR)? : ")

    category = pick_category()

    now = datetime.now()
    entry = {
        "id": data["next_id"],
        "title": title,
        "amount": amount,
        "category": category,
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
    }

    data["expenses"].append(entry)
    data["next_id"] += 1

    print(colored(f"Saved! Expense #{entry['id']} recorded on {entry['date']} at {entry['time']}.",
                   Fore.GREEN if COLOR_ENABLED else None))

    check_budget(data)  # Bonus: warn if this pushes user over budget


def ask_valid_amount(prompt_text):
    """Keeps asking until the user gives a positive number."""
    while True:
        raw_value = input(prompt_text)
        try:
            value = float(raw_value)
            if value <= 0:
                print("Amount has to be greater than zero.")
                continue
            return round(value, 2)
        except ValueError:
            print("That's not a valid number, try again.")


def pick_category():
    print("Choose a category:")
    for index, name in enumerate(VALID_CATEGORIES, start=1):
        print(f"   {index}) {name}")

    while True:
        raw_choice = input(f"Enter 1-{len(VALID_CATEGORIES)}: ")
        try:
            choice_num = int(raw_choice)
            if 1 <= choice_num <= len(VALID_CATEGORIES):
                return VALID_CATEGORIES[choice_num - 1]
            print("Number out of range, try again.")
        except ValueError:
            print("Please type a number.")


# -------------------------------------------------------------------
# Feature 2: Display all expenses in a table
# -------------------------------------------------------------------
def display_expenses(expense_list, heading="ALL EXPENSES"):
    if not expense_list:
        print(colored("\nNothing to show yet.", Fore.YELLOW if COLOR_ENABLED else None))
        return

    print(f"\n{'='*74}")
    print(f"{heading:^74}")
    print(f"{'='*74}")
    print(f"{'ID':<4}{'Date':<12}{'Time':<10}{'Title':<16}{'Category':<12}{'Amount':>12}")
    print("-" * 74)

    running_total = 0
    for exp in expense_list:
        time_value = exp.get("time", "--:--:--")  # older entries may not have a time
        print(f"{exp['id']:<4}{exp['date']:<12}{time_value:<10}{exp['title'][:14]:<16}"
              f"{exp['category']:<12}{'PKR ' + format(exp['amount'], '.2f'):>12}")
        running_total += exp["amount"]

    print("-" * 74)
    print(colored(f"{'TOTAL':<58}{'PKR ' + format(running_total, '.2f'):>16}",
                   Fore.CYAN if COLOR_ENABLED else None))


# -------------------------------------------------------------------
# Feature 3: Category-wise breakdown with percentages
# -------------------------------------------------------------------
def summarize_by_category(data):
    expenses = data["expenses"]
    if not expenses:
        print("\nNo expenses recorded yet, nothing to summarize.")
        return

    totals = {}
    for exp in expenses:
        totals[exp["category"]] = totals.get(exp["category"], 0) + exp["amount"]

    grand_total = sum(totals.values())

    print(f"\n{'--- SPENDING BY CATEGORY ---':^50}")
    for category, amount in sorted(totals.items(), key=lambda item: item[1], reverse=True):
        share = (amount / grand_total) * 100
        bar = "#" * int(share // 4)  # simple visual bar out of ~25 blocks
        print(f"{category:<12} PKR {amount:>9.2f}  ({share:5.1f}%)  {bar}")


# -------------------------------------------------------------------
# Feature 4: Filter expenses by a chosen category
# -------------------------------------------------------------------
def search_category(data):
    if not data["expenses"]:
        print("\nNo expenses recorded yet.")
        return

    category = pick_category()
    matches = [exp for exp in data["expenses"] if exp["category"] == category]
    display_expenses(matches, heading=f"{category.upper()} EXPENSES")


# -------------------------------------------------------------------
# Feature 5: Edit an existing expense (Bonus feature)
# -------------------------------------------------------------------
def modify_expense(data):
    if not data["expenses"]:
        print("\nNo expenses recorded yet.")
        return

    display_expenses(data["expenses"])
    exp = find_expense_by_id(data)
    if exp is None:
        return

    print(f"\nEditing expense #{exp['id']} - leave blank to keep current value.")

    new_title = input(f"Title [{exp['title']}]: ").strip()
    if new_title:
        exp["title"] = new_title

    new_amount = input(f"Amount [{exp['amount']}]: ").strip()
    if new_amount:
        try:
            value = float(new_amount)
            if value > 0:
                exp["amount"] = round(value, 2)
            else:
                print("Amount must be positive, keeping old value.")
        except ValueError:
            print("Invalid number, keeping old value.")

    change_category = input(f"Change category from '{exp['category']}'? (y/n): ").strip().lower()
    if change_category == "y":
        exp["category"] = pick_category()

    print(colored("Expense updated!", Fore.GREEN if COLOR_ENABLED else None))


# -------------------------------------------------------------------
# Feature 6: Delete an expense
# -------------------------------------------------------------------
def remove_expense(data):
    if not data["expenses"]:
        print("\nNo expenses recorded yet.")
        return

    display_expenses(data["expenses"])
    exp = find_expense_by_id(data)
    if exp is None:
        return

    sure = input(f"Delete '{exp['title']}' (PKR {exp['amount']})? (y/n): ").strip().lower()
    if sure == "y":
        data["expenses"].remove(exp)
        print(colored("Expense removed.", Fore.GREEN if COLOR_ENABLED else None))
    else:
        print("Cancelled, nothing was deleted.")


def find_expense_by_id(data):
    """Shared helper used by both edit and delete."""
    try:
        target_id = int(input("\nEnter the expense ID: "))
    except ValueError:
        print("That's not a valid ID.")
        return None

    for exp in data["expenses"]:
        if exp["id"] == target_id:
            return exp

    print(f"No expense found with ID {target_id}.")
    return None


# -------------------------------------------------------------------
# Feature 7: Sort expenses by amount or date (Bonus feature)
# -------------------------------------------------------------------
def sort_expenses(data):
    if not data["expenses"]:
        print("\nNo expenses recorded yet.")
        return

    print("\nSort by:")
    print("   1) Amount (highest first)")
    print("   2) Date (newest first)")
    choice = input("Choose 1 or 2: ").strip()

    if choice == "1":
        sorted_list = sorted(data["expenses"], key=lambda exp: exp["amount"], reverse=True)
        display_expenses(sorted_list, heading="SORTED BY AMOUNT")
    elif choice == "2":
        sorted_list = sorted(data["expenses"], key=lambda exp: exp["date"], reverse=True)
        display_expenses(sorted_list, heading="SORTED BY DATE")
    else:
        print("Invalid choice.")


# -------------------------------------------------------------------
# Feature 8: Monthly budget tracking (Bonus feature)
# -------------------------------------------------------------------
def set_budget(data):
    amount = ask_valid_amount("Set your monthly budget (PKR): ")
    data["monthly_budget"] = amount
    print(colored(f"Monthly budget set to PKR {amount:.2f}.",
                   Fore.GREEN if COLOR_ENABLED else None))


def check_budget(data):
    budget = data.get("monthly_budget")
    if budget is None:
        return  # user hasn't set a budget, nothing to check

    current_month = datetime.now().strftime("%Y-%m")
    month_spend = sum(
        exp["amount"] for exp in data["expenses"] if exp["date"].startswith(current_month)
    )

    if month_spend > budget:
        over_by = month_spend - budget
        print(colored(
            f"WARNING: You've spent PKR {month_spend:.2f} this month, "
            f"which is PKR {over_by:.2f} over your PKR {budget:.2f} budget!",
            Fore.RED if COLOR_ENABLED else None
        ))
    else:
        remaining = budget - month_spend
        print(colored(f"You have PKR {remaining:.2f} left in this month's budget.",
                       Fore.YELLOW if COLOR_ENABLED else None))


# -------------------------------------------------------------------
# Feature 9: Export everything to a CSV file (Bonus feature)
# -------------------------------------------------------------------
def export_to_csv(data):
    if not data["expenses"]:
        print("\nNothing to export yet.")
        return

    filename = "expenses_export.csv"
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Date", "Time", "Title", "Category", "Amount (PKR)"])
        for exp in data["expenses"]:
            writer.writerow([exp["id"], exp["date"], exp.get("time", ""),
                              exp["title"], exp["category"], exp["amount"]])

    print(colored(f"Exported {len(data['expenses'])} expenses to {filename}.",
                   Fore.GREEN if COLOR_ENABLED else None))


# -------------------------------------------------------------------
# Feature 10: Monthly statistics - which month spent the most (Bonus)
# -------------------------------------------------------------------
def monthly_report(data):
    if not data["expenses"]:
        print("\nNo expenses recorded yet.")
        return

    monthly_totals = {}
    for exp in data["expenses"]:
        month_key = exp["date"][:7]  # "YYYY-MM"
        monthly_totals[month_key] = monthly_totals.get(month_key, 0) + exp["amount"]

    print(f"\n{'--- MONTHLY SPENDING REPORT ---':^50}")
    for month, total in sorted(monthly_totals.items()):
        print(f"{month:<10} PKR {total:>10.2f}")

    busiest_month = max(monthly_totals, key=monthly_totals.get)
    print(colored(
        f"\nHighest spending month: {busiest_month} "
        f"(PKR {monthly_totals[busiest_month]:.2f})",
        Fore.CYAN if COLOR_ENABLED else None
    ))


# -------------------------------------------------------------------
# Main menu loop
# -------------------------------------------------------------------
MENU_TEXT = """
====================================================
         PERSONAL EXPENSE TRACKER
====================================================
 1. Add Expense
 2. View All Expenses
 3. Category Summary
 4. Filter by Category
 5. Edit an Expense
 6. Delete an Expense
 7. Sort Expenses
 8. Set Monthly Budget
 9. Export to CSV
10. Monthly Report
11. Save & Exit
====================================================
"""


def main():
    data = load_data()
    print(f"Welcome back! {len(data['expenses'])} expense(s) loaded.")

    while True:
        print(MENU_TEXT)
        choice = input("Choose an option (1-11): ").strip()

        if choice == "1":
            track_expense(data)
        elif choice == "2":
            display_expenses(data["expenses"])
        elif choice == "3":
            summarize_by_category(data)
        elif choice == "4":
            search_category(data)
        elif choice == "5":
            modify_expense(data)
        elif choice == "6":
            remove_expense(data)
        elif choice == "7":
            sort_expenses(data)
        elif choice == "8":
            set_budget(data)
        elif choice == "9":
            export_to_csv(data)
        elif choice == "10":
            monthly_report(data)
        elif choice == "11":
            save_data(data)
            print("All data saved. Goodbye!")
            break
        else:
            print("Please enter a number between 1 and 11.")

        save_data(data)  # auto-save after every action so nothing gets lost


if __name__ == "__main__":
    main()
