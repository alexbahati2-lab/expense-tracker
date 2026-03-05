import tkinter as tk
from tkinter import ttk
from database import get_summary, get_transactions

class Dashboard:
    def __init__(self, parent, show_screen_callback, session):
        self.parent = parent
        self.show_screen_callback = show_screen_callback
        self.session = session

        # ✅ Main frame
        self.frame = tk.Frame(self.parent, bg="white")
        self.frame.pack(fill="both", expand=True)

        # Logged in user info
        user = self.session.get_user()
        if user:
            user_text = f"Logged in as: {user['username']} ({user['type']})"
        else:
            user_text = "Not logged in"
        tk.Label(self.frame, text=user_text, font=("Arial", 14), bg="white").pack(pady=10)

        # Title
        tk.Label(
            self.frame,
            text="📊 Dashboard",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#333"
        ).pack(pady=10)

        # Summary cards
        total_income, total_expenses, balance = get_summary()
        summary_frame = tk.Frame(self.frame, bg="white")
        summary_frame.pack(pady=10)

        income_btn = tk.Button(
            summary_frame,
            text=f"Total Income: Ksh. {total_income}",
            font=("Arial", 14, "bold"),
            fg="green",
            bg="white",
            relief="flat",
            cursor="hand2",
            command=lambda: self.show_screen_callback("income")
        )
        income_btn.grid(row=0, column=0, padx=20, pady=10)

        expenses_btn = tk.Button(
            summary_frame,
            text=f"Total Expenses: Ksh. {total_expenses}",
            font=("Arial", 14, "bold"),
            fg="red",
            bg="white",
            relief="flat",
            cursor="hand2",
            command=lambda: self.show_screen_callback("expenses")
        )
        expenses_btn.grid(row=0, column=1, padx=20, pady=10)

        balance_btn = tk.Button(
            summary_frame,
            text=f"Net Balance: Ksh. {balance}",
            font=("Arial", 14, "bold"),
            fg="blue",
            bg="white",
            relief="flat",
            cursor="hand2",
            command=lambda: self.show_screen_callback("net")
        )
        balance_btn.grid(row=0, column=2, padx=20, pady=10)

        # Recent transactions
        tk.Label(self.frame, text="Recent Transactions", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

        columns = ("ID", "Type", "Category", "Amount", "Date", "Notes")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings", height=5)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(fill="x", padx=20, pady=10)

        self.load_recent_transactions()

    def load_recent_transactions(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        transactions = get_transactions()[:5]  # show latest 5
        for tx in transactions:
            self.tree.insert("", "end", values=tx)
