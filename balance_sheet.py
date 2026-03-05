import tkinter as tk
from tkinter import ttk
from database import get_summary, get_category_summary


class BalanceScreen:
    def __init__(self, parent, session):
        self.parent = parent
        self.session = session

        self.frame = tk.Frame(self.parent, bg="#f5f6fa")  # light background
        self.frame.pack(fill="both", expand=True)

        # Title
        tk.Label(
            self.frame,
            text="📊 Balance Sheet",
            font=("Arial", 20, "bold"),
            bg="#f5f6fa",
            fg="#2f3640"
        ).pack(pady=15)

        # Display current user at top
        user = self.session.get_user()
        if user:
            user_text = f"Logged in as: {user['username']} ({user['type']})"
        else:
            user_text = "Not logged in"
        tk.Label(
            self.frame,
            text=user_text,
            font=("Arial", 12, "italic"),
            bg="#f5f6fa",
            fg="#555"
        ).pack(anchor="ne", padx=10)

        # Totals
        username = user['username'] if user else None
        total_income, total_expenses, balance = get_summary(username=username)
        summary_frame = tk.Frame(self.frame, bg="#f5f6fa")
        summary_frame.pack(pady=10)

        # --- Card style helper ---
        def create_card(master, title, value, color):
            card = tk.Frame(master, bg="white", bd=2, relief="groove", padx=20, pady=15)
            tk.Label(
                card, text=title,
                font=("Arial", 12, "bold"),
                bg="white", fg=color
            ).pack()

            # Smart display for Net Balance
            if title == "Net Balance":
                if value > 0:
                    display_text = f"Ksh. {value} (Surplus 😊)"
                    fg_color = "green"
                elif value < 0:
                    display_text = f"Ksh. {value} (Deficit ⚠️)"
                    fg_color = "red"
                else:
                    display_text = f"Ksh. {value} (Balanced ⚖️)"
                    fg_color = "blue"
            else:
                display_text = f"Ksh. {value}"
                fg_color = color

            tk.Label(
                card, text=display_text,
                font=("Arial", 14, "bold"),
                bg="white", fg=fg_color
            ).pack()

            return card

        # Create summary cards
        income_card = create_card(summary_frame, "Total Income", total_income, "green")
        expense_card = create_card(summary_frame, "Total Expenses", total_expenses, "red")
        balance_card = create_card(summary_frame, "Net Balance", balance, "blue")

        income_card.grid(row=0, column=0, padx=10)
        expense_card.grid(row=0, column=1, padx=10)
        balance_card.grid(row=0, column=2, padx=10)

        # Income categories
        tk.Label(
            self.frame, text="Income by Category",
            font=("Arial", 14, "bold"),
            bg="#f5f6fa", fg="green"
        ).pack(pady=8)
        self.income_tree = self.create_treeview(["Category", "Total"])
        self.populate_tree(self.income_tree, get_category_summary("income", username=username))

        # Expense categories
        tk.Label(
            self.frame, text="Expenses by Category",
            font=("Arial", 14, "bold"),
            bg="#f5f6fa", fg="red"
        ).pack(pady=8)
        self.expense_tree = self.create_treeview(["Category", "Total"])
        self.populate_tree(self.expense_tree, get_category_summary("expense", username=username))

        # Final balance footer
        footer_text = f"Final Balance: Ksh. {balance}"
        footer = tk.Label(
            self.frame, text=footer_text,
            font=("Arial", 16, "bold"),
            bg="#f5f6fa", fg="darkblue"
        )
        footer.pack(pady=20)

    def create_treeview(self, columns):
        style = ttk.Style()
        style.configure("Treeview", rowheight=25, font=("Arial", 11))
        style.configure("Treeview.Heading", font=("Arial", 12, "bold"))

        tree = ttk.Treeview(self.frame, columns=columns, show="headings", height=6)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=200)

        # Striped rows
        tree.tag_configure("oddrow", background="white")
        tree.tag_configure("evenrow", background="#f1f2f6")

        tree.pack(fill="x", padx=30, pady=5)
        return tree

    def populate_tree(self, tree, data):
        for i, row in enumerate(data):
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            tree.insert("", "end", values=row, tags=(tag,))
