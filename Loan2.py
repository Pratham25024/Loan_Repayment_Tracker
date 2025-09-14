import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime
import csv

def export_to_csv():
    cursor.execute("SELECT date, amount, remaining FROM transactions ORDER BY id ASC")
    rows = cursor.fetchall()
    with open("loan_statement.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Amount Paid", "Remaining Balance"])
        writer.writerows(rows)
    messagebox.showinfo("Export Successful", "Transaction history saved to loan_statement.csv")

# ---------------- Database Setup ----------------
conn = sqlite3.connect("loan_records.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS loan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    borrowed REAL,
    remaining REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    amount REAL,
    remaining REAL
)
""")
conn.commit()

# ---------------- GUI Setup ----------------
root = tk.Tk()
root.title("Loan Repayment Tracker")

tk.Label(root, text="Enter Borrowed Amount:").pack(pady=(8,0))
entry_borrowed = tk.Entry(root)
entry_borrowed.pack(padx=10, pady=(0,8))

tk.Button(root, text="Set Borrowed", width=20).pack()  # we will configure command later

tk.Label(root, text="Enter Repayment Amount:").pack(pady=(8,0))
entry_repay = tk.Entry(root)
entry_repay.pack(padx=10, pady=(0,8))

tk.Button(root, text="Add Repayment", width=20).pack()  # will configure command later

tk.Label(root, text="📌 Transaction History:").pack(pady=(8,0))
text_history = tk.Text(root, height=15, width=60)   # <-- text_history declared here
text_history.pack(padx=10, pady=(0,8))

# Helper to find the single loan row (if exists)
def get_loan_row():
    cursor.execute("SELECT id, borrowed, remaining FROM loan LIMIT 1")
    return cursor.fetchone()  # None if no loan set

# ---------------- Functions ----------------
def update_display():
    """Refresh the transaction history & current loan balance shown in text_history."""
    text_history.delete("1.0", tk.END)
    loan = get_loan_row()
    if loan:
        loan_id, borrowed, remaining = loan
        text_history.insert(tk.END, f"Borrowed: {borrowed} | Remaining: {remaining}\n\n")
    else:
        text_history.insert(tk.END, "No loan set. Please enter borrowed amount and click 'Set Borrowed'.\n\n")

    cursor.execute("SELECT date, amount, remaining FROM transactions ORDER BY id ASC")
    rows = cursor.fetchall()
    if rows:
        for r in rows:
            text_history.insert(tk.END, f"{r[0]} → Paid {r[1]} | Remaining: {r[2]}\n")
    else:
        text_history.insert(tk.END, "No transactions yet.\n")

def set_borrowed():
    """Set (or reset) the borrowed amount and clear previous transactions."""
    try:
        borrowed = float(entry_borrowed.get())
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number for borrowed amount.")
        return

    # Clear old loan + transactions
    cursor.execute("DELETE FROM loan")
    cursor.execute("DELETE FROM transactions")
    conn.commit()

    # Insert new loan
    cursor.execute("INSERT INTO loan (borrowed, remaining) VALUES (?, ?)", (borrowed, borrowed))
    conn.commit()

    messagebox.showinfo("Loan Set", f"Borrowed Amount set to {borrowed}")
    entry_borrowed.delete(0, tk.END)
    update_display()

def add_repayment():
    """Add a repayment transaction and update remaining balance."""
    try:
        repayment = float(entry_repay.get())
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number for repayment.")
        return

    if repayment <= 0:
        messagebox.showwarning("Warning", "Repayment must be greater than 0")
        return

    loan = get_loan_row()
    if not loan:
        messagebox.showerror("Error", "Please set borrowed amount first")
        return

    loan_id, borrowed, remaining = loan

    if repayment > remaining:
        messagebox.showwarning("Warning", f"You tried to pay {repayment}, but only {remaining} is left.")
        return

    new_remaining = remaining - repayment

    # Save transaction
    cursor.execute(
        "INSERT INTO transactions (date, amount, remaining) VALUES (?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M"), repayment, new_remaining)
    )
    # Update loan balance
    cursor.execute("UPDATE loan SET remaining=? WHERE id=?", (new_remaining, loan_id))
    conn.commit()

    messagebox.showinfo("Success", f"Paid {repayment}. Remaining: {new_remaining}")
    entry_repay.delete(0, tk.END)
    update_display()

# ----------------- wire buttons after functions are defined -----------------
# (we created the Button widgets earlier; now set their commands)
# find the buttons by traversing children (or you can create and assign directly)
# but simplest: create direct button objects and re-pack (cleaner). We'll destroy the earlier
# placeholder buttons and create proper ones:

# destroy the two placeholder buttons (they were created earlier)
for widget in root.pack_slaves():
    if isinstance(widget, tk.Button) and widget.cget("text") in ("Set Borrowed", "Add Repayment"):
        widget.destroy()

# create real buttons with attached commands
btn_set = tk.Button(root, text="Set Borrowed", width=20, command=set_borrowed)
btn_set.pack(pady=(0,6))

btn_add = tk.Button(root, text="Add Repayment", width=20, command=add_repayment)
btn_add.pack(pady=(0,6))
btn_export = tk.Button(root, text="Export to CSV", width=20, command=export_to_csv)
btn_export.pack(pady=(0,6))

# Load existing data (if any)
update_display()

root.mainloop()
