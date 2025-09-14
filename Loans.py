import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime

# Database setup
conn = sqlite3.connect("loan_records.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        amount REAL,
        remaining REAL
    )
""")
conn.commit()

# Loan variables
borrowed_amount = 0
remaining = 0

# Functions
def set_borrowed():
    global borrowed_amount, remaining
    try:
        borrowed_amount = float(entry_borrowed.get())
        remaining = borrowed_amount
        cursor.execute("DELETE FROM transactions")  # clear old records
        conn.commit()
        messagebox.showinfo("Loan Set", f"Borrowed Amount set to {borrowed_amount}")
        update_display()
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number.")

def add_repayment():
    global remaining
    try:
        repayment = float(entry_repay.get())
        if repayment <= 0:
            messagebox.showwarning("Warning", "Repayment must be greater than 0")
            return
        if repayment > remaining:
            messagebox.showwarning("Warning", f"You tried to pay {repayment}, but only {remaining} is left.")
            return
        
        remaining -= repayment
        cursor.execute("INSERT INTO transactions (date, amount, remaining) VALUES (?, ?, ?)",
                       (datetime.now().strftime("%Y-%m-%d %H:%M"), repayment, remaining))
        conn.commit()
        
        messagebox.showinfo("Success", f"Paid {repayment}. Remaining: {remaining}")
        update_display()
        
        if remaining == 0:
            messagebox.showinfo("Done", "🎉 Loan fully repaid! Congratulations!")
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid repayment amount.")

def update_display():
    text_history.delete("1.0", tk.END)
    cursor.execute("SELECT * FROM transactions")
    rows = cursor.fetchall()
    for r in rows:
        text_history.insert(tk.END, f"{r[1]} → Paid {r[2]} | Remaining: {r[3]}\n")

# GUI setup
root = tk.Tk()
root.title("Loan Repayment Tracker")

tk.Label(root, text="Enter Borrowed Amount:").pack()
entry_borrowed = tk.Entry(root)
entry_borrowed.pack()
tk.Button(root, text="Set Borrowed", command=set_borrowed).pack()

tk.Label(root, text="Enter Repayment Amount:").pack()
entry_repay = tk.Entry(root)
entry_repay.pack()
tk.Button(root, text="Add Repayment", command=add_repayment).pack()

tk.Label(root, text="📌 Transaction History:").pack()
text_history = tk.Text(root, height=10, width=40)
text_history.pack()

root.mainloop()
