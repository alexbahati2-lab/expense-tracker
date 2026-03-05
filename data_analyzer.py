import sqlite3
from tkinter import *
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

DB_NAME = "tracker.db"

# ✅ Database helper
def get_connection():
    return sqlite3.connect(DB_NAME)

class DataAnalyzer:
    def __init__(self, master):
        self.master = master
        self.master.title("Data Analyzer 📊")
        self.master.geometry("950x720")
        self.master.configure(bg="#f4f6f9")

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        Label(
            self.master,
            text="📈 Income & Expense Analytics Dashboard",
            font=("Segoe UI", 18, "bold"),
            bg="#f4f6f9",
            fg="#2c3e50"
        ).pack(pady=15)

        # --- Summary cards frame ---
        self.summary_frame = Frame(self.master, bg="#f4f6f9")
        self.summary_frame.pack(pady=5)

        self.income_card = self.create_card(self.summary_frame, "Total Income", "Ksh 0", "#27ae60")
        self.expense_card = self.create_card(self.summary_frame, "Total Expense", "Ksh 0", "#c0392b")
        self.net_card = self.create_card(self.summary_frame, "Net Balance", "Ksh 0", "#2980b9")

        self.income_card.grid(row=0, column=0, padx=15, pady=10)
        self.expense_card.grid(row=0, column=1, padx=15, pady=10)
        self.net_card.grid(row=0, column=2, padx=15, pady=10)

        # --- Graph Frame ---
        self.graph_frame = Frame(self.master, bg="#f4f6f9")
        self.graph_frame.pack(pady=15, fill=BOTH, expand=True)

        Button(
            self.master, text="🔄 Refresh Data",
            command=self.load_data,
            bg="#3498db", fg="white", font=("Segoe UI", 11, "bold"),
            relief="flat", padx=10, pady=6, cursor="hand2"
        ).pack(pady=10)

    def create_card(self, parent, title, value, color):
        """Creates a rounded 'card' style stat box"""
        frame = Frame(parent, bg="white", bd=0, relief="solid", padx=25, pady=15)
        frame.configure(highlightbackground=color, highlightthickness=2)
        Label(frame, text=title, font=("Segoe UI", 12, "bold"), bg="white", fg=color).pack(anchor="w")
        lbl = Label(frame, text=value, font=("Segoe UI", 14, "bold"), bg="white", fg="#2c3e50")
        lbl.pack(anchor="center", pady=5)
        return frame

    def load_data(self):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='income'")
        total_income = cursor.fetchone()[0] or 0

        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='expense'")
        total_expense = cursor.fetchone()[0] or 0

        net = total_income - total_expense

        # Update cards
        self.income_card.winfo_children()[1].config(text=f"Ksh {total_income:,.0f}")
        self.expense_card.winfo_children()[1].config(text=f"Ksh {total_expense:,.0f}")
        self.net_card.winfo_children()[1].config(text=f"Ksh {net:,.0f}")

        # --- Line chart (Income vs Expense trend) ---
        cursor.execute("""
            SELECT strftime('%Y-%m', date),
                   SUM(CASE WHEN type='income' THEN amount ELSE 0 END),
                   SUM(CASE WHEN type='expense' THEN amount ELSE 0 END)
            FROM transactions
            GROUP BY strftime('%Y-%m', date)
            ORDER BY strftime('%Y-%m', date)
        """)
        rows = cursor.fetchall()
        months = [r[0] for r in rows]
        incomes = [r[1] for r in rows]
        expenses = [r[2] for r in rows]

        # --- Donut chart (Expense by Category) ---
        cursor.execute("""
            SELECT category, SUM(amount)
            FROM transactions
            WHERE type='expense'
            GROUP BY category
        """)
        pie_data = cursor.fetchall()
        conn.close()

        # --- Clear old plots ---
        for w in self.graph_frame.winfo_children():
            w.destroy()

        fig = Figure(figsize=(8.5, 6.5), dpi=100)
        ax1 = fig.add_subplot(211)
        ax2 = fig.add_subplot(212)

        # --- Line Chart ---
        if months:
            x = np.arange(len(months))
            ax1.plot(x, incomes, marker='o', color='#27ae60', label="Income", linewidth=2)
            ax1.plot(x, expenses, marker='o', color='#c0392b', label="Expense", linewidth=2)
            ax1.set_xticks(x)
            ax1.set_xticklabels(months, rotation=45, ha="right", fontsize=8)
            ax1.set_title("Monthly Income vs Expense Trend", fontsize=12, fontweight="bold")
            ax1.grid(alpha=0.3)
            ax1.legend()
        else:
            ax1.text(0.5, 0.5, "No transaction data yet", ha='center', va='center', color='gray')
            ax1.axis('off')

        # --- Donut Chart ---
        if pie_data:
            categories, amounts = zip(*pie_data)
            wedges, texts, autotexts = ax2.pie(
                amounts, labels=categories,
                autopct='%1.1f%%', startangle=140,
                wedgeprops=dict(width=0.35, edgecolor='white'),
                textprops=dict(color="#2c3e50")
            )
            ax2.set_title("Expense Breakdown by Category", fontsize=12, fontweight="bold")
        else:
            ax2.text(0.5, 0.5, "No Expense Data Yet", ha='center', va='center', color='gray')
            ax2.axis("off")

        fig.tight_layout(pad=3.0)
        canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=BOTH, expand=True)

# ✅ Run standalone for testing
if __name__ == "__main__":
    root = Tk()
    app = DataAnalyzer(root)
    root.mainloop()
