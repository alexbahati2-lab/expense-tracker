import tkinter as tk
from tkinter import ttk
from database import get_summary, get_daily_summary
from datetime import datetime

class NetScreen:
    def __init__(self, parent, show_screen, session_manager):
        self.parent = parent
        self.show_screen = show_screen
        self.session = session_manager

        self.frame = tk.Frame(self.parent, bg="#f5f6fa")
        self.frame.pack(fill="both", expand=True)

        # Title
        tk.Label(
            self.frame, text="💰 Net Balance Overview",
            font=("Arial", 20, "bold"), bg="#f5f6fa", fg="#2f3640"
        ).pack(pady=20)

        # Show logged-in user
        current_user = self.session.get_user()
        user_text = "Not logged in"
        if current_user:
            user_text = f"Logged in as: {current_user['username']} ({current_user['type']})"
        tk.Label(
            self.frame,
            text=user_text,
            font=("Arial", 12, "italic"),
            bg="#f5f6fa",
            fg="#555"
        ).pack(anchor="ne", padx=10)

        # Fetch summary for the user
        username = current_user['username'] if current_user else None
        total_income, total_expenses, balance = get_summary(username=username)

        # Card creator
        def create_card(master, title, value, color):
            card = tk.Frame(master, bg="white", bd=2, relief="groove", padx=30, pady=20)
            tk.Label(card, text=title, font=("Arial", 12, "bold"), bg="white", fg=color).pack()
            tk.Label(card, text=value, font=("Arial", 16, "bold"), bg="white", fg=color).pack()
            return card

        # Cards row
        card_frame = tk.Frame(self.frame, bg="#f5f6fa")
        card_frame.pack(pady=20)

        income_card = create_card(card_frame, "Total Income", f"Ksh. {total_income}", "green")
        expense_card = create_card(card_frame, "Total Expenses", f"Ksh. {total_expenses}", "red")

        # Net balance with status
        if balance > 0:
            balance_text = f"Ksh. {balance} (Surplus 😊)"
            color = "green"
        elif balance < 0:
            balance_text = f"Ksh. {balance} (Deficit ⚠️)"
            color = "red"
        else:
            balance_text = f"Ksh. {balance} (Balanced ⚖️)"
            color = "blue"

        balance_card = create_card(card_frame, "Net Balance", balance_text, color)

        # Grid layout
        income_card.grid(row=0, column=0, padx=15)
        expense_card.grid(row=0, column=1, padx=15)
        balance_card.grid(row=0, column=2, padx=15)

        # ---- Daily breakdown ----
        tk.Label(
            self.frame, text="📅 Daily Net Balances",
            font=("Arial", 16, "bold"), bg="#f5f6fa", fg="#2d3436"
        ).pack(pady=10)

        # Treeview
        self.tree = ttk.Treeview(
            self.frame,
            columns=("Date", "Income", "Expenses", "Net Balance"),
            show="headings", height=8
        )
        self.tree.heading("Date", text="Date")
        self.tree.heading("Income", text="Income")
        self.tree.heading("Expenses", text="Expenses")
        self.tree.heading("Net Balance", text="Net Balance")

        self.tree.column("Date", anchor="center", width=150)
        self.tree.column("Income", anchor="center", width=120)
        self.tree.column("Expenses", anchor="center", width=120)
        self.tree.column("Net Balance", anchor="center", width=150)

        self.tree.pack(fill="x", padx=30, pady=5)

        # Insert daily data for this user
        daily_data = get_daily_summary(username=username)
        for day, inc, exp, net in daily_data:
            if net > 0:
                status = f"Ksh. {net} (Surplus)"
            elif net < 0:
                status = f"Ksh. {net} (Deficit)"
            else:
                status = f"Ksh. {net} (Balanced)"
            self.tree.insert("", "end", values=(day, f"Ksh. {inc}", f"Ksh. {exp}", status))

        # Last updated footer
        last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        tk.Label(
            self.frame, text=f"Last updated: {last_updated}",
            font=("Arial", 10), bg="#f5f6fa", fg="#636e72"
        ).pack(pady=10)

        # Back button
        tk.Button(
            self.frame, text="⬅ Back to Dashboard",
            font=("Arial", 12), bg="#3498db", fg="white",
            command=lambda: self.show_screen("dashboard")
        ).pack(pady=20)
