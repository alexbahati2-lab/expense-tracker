import tkinter as tk
from database import init_db
from sidebar import Sidebar
from dashboard import Dashboard
from income import Income
from expenses import Expenses
from balance_sheet import BalanceScreen
from net import NetScreen
from session_manager import SessionManager
from login import LoginScreen
from data_analyzer import DataAnalyzer


class ExpenseTrackerApp:
    def __init__(self, root):
        self.session = SessionManager()

        self.root = root
        self.root.title("Income & Expense Tracker 💰")
        self.root.geometry("1000x600")
        self.root.config(bg="#f0f2f5")

        # Sidebar
        self.sidebar = Sidebar(self.root, self.show_screen, self.session)

        # Main content frame
        self.content_frame = tk.Frame(self.root, bg="white")
        self.content_frame.pack(side="right", fill="both", expand=True)

        # Start with login screen
        self.show_screen("login")

    def show_screen(self, screen_name):
        # Clear existing widgets
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        if screen_name == "login":
            LoginScreen(
                self.content_frame,
                self.show_screen,
                self.update_sidebar,
                self.session
            )
        elif screen_name == "dashboard":
            # Show your existing dashboard UI
            dashboard = Dashboard(self.content_frame, self.show_screen, self.session)

            # ✅ Add the "Data Analyzer" button at the bottom of the dashboard
            analyzer_btn = tk.Button(
                self.content_frame,
                text="📊 Open Data Analyzer",
                bg="#1976D2",
                fg="white",
                font=("Arial", 11, "bold"),
                relief="flat",
                padx=10,
                pady=6,
                command=self.open_analyzer
            )
            analyzer_btn.pack(side="bottom", pady=20)

        elif screen_name == "income":
            Income(self.content_frame, self.show_screen, self.session)
        elif screen_name == "expenses":
            Expenses(self.content_frame, self.show_screen, self.session)
        elif screen_name == "balance_sheet":
            BalanceScreen(self.content_frame, self.session)
        elif screen_name == "net":
            NetScreen(self.content_frame, self.show_screen, self.session)

    def open_analyzer(self):
        """Open the Data Analyzer window."""
        analyzer_window = tk.Toplevel(self.root)
        DataAnalyzer(analyzer_window)

    def update_sidebar(self, username, user_type):
        self.sidebar.set_user(username, user_type)


if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()
