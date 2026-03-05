import tkinter as tk
from tkinter import ttk, messagebox
from database import add_expense, get_all_expenses
import datetime


class Expenses:
    def __init__(self, parent, show_screen_callback, session):
        self.parent = parent
        self.show_screen_callback = show_screen_callback
        self.session = session

        # ✅ Corrected: use self.frame instead of plain frame
        self.frame = tk.Frame(self.parent, bg="white")
        self.frame.pack(fill="both", expand=True)

        # Current user info
        self.current_user = self.session.get_user()
        if self.current_user:
            user_text = f"Logged in as: {self.current_user['username']} ({self.current_user['type']})"
        else:
            user_text = "Not logged in"

        tk.Label(
            self.frame,
            text=user_text,
            font=("Arial", 14),
            bg="white"
        ).pack(pady=10)

        # Title
        tk.Label(
            self.frame,
            text="➖ Add Expense",
            font=("Arial", 18, "bold"),
            bg="#f5f6fa", fg="red"
        ).pack(pady=10)

        # Back button
        if self.show_screen_callback:
            tk.Button(
                self.frame,
                text="⬅ Back to Dashboard",
                command=lambda: self.show_screen_callback("dashboard"),
                bg="red", fg="white", font=("Arial", 10, "bold")
            ).pack(pady=5)

        # Expense form
        form_frame = tk.Frame(self.frame, bg="#f5f6fa")
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Category:", bg="#f5f6fa").grid(row=0, column=0, padx=5, pady=5)
        self.category_entry = tk.Entry(form_frame)
        self.category_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Amount:", bg="#f5f6fa").grid(row=1, column=0, padx=5, pady=5)
        self.amount_entry = tk.Entry(form_frame)
        self.amount_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Notes (optional):", bg="#f5f6fa").grid(row=2, column=0, padx=5, pady=5)
        self.notes_entry = tk.Text(form_frame, height=4, width=30, wrap="word")
        self.notes_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Button(
            form_frame,
            text="Add Expense",
            command=self.add_expense,
            bg="red", fg="white", font=("Arial", 10, "bold")
        ).grid(row=3, column=0, columnspan=2, pady=10)

        # Expense table
        self.tree = ttk.Treeview(
            self.frame,
            columns=("Category", "Amount", "Date", "Notes"),
            show="headings",
            height=10
        )
        self.tree.heading("Category", text="Category")
        self.tree.heading("Amount", text="Amount (Ksh)")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Notes", text="Notes")

        self.tree.column("Category", width=150, anchor="center")
        self.tree.column("Amount", width=100, anchor="e")
        self.tree.column("Date", width=120, anchor="center")
        self.tree.column("Notes", width=300, anchor="w", stretch=True)

        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        # Double-click for notes
        self.tree.bind("<Double-1>", self.show_notes_popup)

        self.load_expenses()

    def add_expense(self):
        if not self.current_user:
            messagebox.showerror("Error", "No user logged in")
            return

        category = self.category_entry.get().strip()
        amount = self.amount_entry.get().strip()
        notes = self.notes_entry.get("1.0", tk.END).strip()
        date = datetime.date.today().isoformat()
        username = self.current_user['username']
        user_type = self.current_user['type']

        if not category or not amount:
            messagebox.showerror("Error", "Please enter both category and amount")
            return

        try:
            add_expense(category, float(amount), username, date, notes, user_type)
            self.load_expenses()
            self.category_entry.delete(0, tk.END)
            self.amount_entry.delete(0, tk.END)
            self.notes_entry.delete("1.0", tk.END)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")

    def load_expenses(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        if not self.current_user:
            return

        for expense in get_all_expenses(username=self.current_user['username']):
            # expense = (id, category, amount, date, notes, user_type)
            _, category, amount, date, notes, _ = expense
            self.tree.insert(
                "", "end",
                values=(category, f"{amount:.2f}", date, notes[:50] + ("..." if len(notes) > 50 else ""))
            )

    def show_notes_popup(self, event):
        """ Show full notes on double-click """
        item = self.tree.selection()
        if item:
            values = self.tree.item(item, "values")
            if values:
                notes = values[-1]
                messagebox.showinfo("Full Notes", notes)
