import tkinter as tk

class Sidebar:
    def __init__(self, parent, show_screen_callback, session, buttons=None):
        self.parent = parent
        self.show_screen_callback = show_screen_callback
        self.session = session

        self.frame = tk.Frame(self.parent, bg="#2f3640", width=220)
        self.frame.pack(side="left", fill="y")

        # Top section for account info
        self.account_label = tk.Label(
            self.frame,
            text="Not logged in",
            font=("Arial", 12, "bold"),
            fg="white",
            bg="#293342",
            pady=15,
            wraplength=180,
            justify="center"
        )
        self.account_label.pack(pady=10, padx=10)

        # Default sidebar buttons
        if buttons is None:
            buttons = [
                ("Dashboard", "dashboard", "#afab73"),
                ("Income", "income", "#28a745"),
                ("Expenses", "expenses", "#dc3545"),
                ("Balance Sheet", "balance_sheet", "#007bff"),
                ("Net Balance", "net", "#17a2b8"),
            ]

        self.nav_buttons = []
        for text, screen, color in buttons:
            btn = tk.Button(
                self.frame,
                text=text,
                bg=color,
                fg="white",
                font=("Arial", 12, "bold"),
                relief="flat",
                state="disabled",  # initially disabled
                command=lambda s=screen: self.show_screen_callback(s),
                padx=10,
                pady=10
            )
            btn.pack(fill="x", pady=5, padx=10)
            self.nav_buttons.append(btn)

        # Login/Signup button
        self.login_btn = tk.Button(
            self.frame,
            text="Login / Signup",
            bg="#6c757d",
            fg="white",
            font=("Arial", 12, "bold"),
            relief="flat",
            command=lambda: self.show_screen_callback("login")
        )
        self.login_btn.pack(side="bottom", pady=10)

    # -------------------- Methods --------------------
    def set_user(self, username, user_type):
        """Update sidebar with logged-in user info"""
        self.session.login(username, user_type)  # update session
        self.account_label.config(text=f"{username} ({user_type.capitalize()})")
        self.enable_buttons()

    def enable_buttons(self):
        """Enable navigation buttons once logged in"""
        for btn in self.nav_buttons:
            btn.config(state="normal")
        self.login_btn.pack_forget()

        if self.session.is_authenticated():
            user = self.session.get_user()
            self.account_label.config(
                text=f"{user['username']} ({user['type'].capitalize()})"
            )

    def disable_buttons(self):
        """Disable navigation buttons when logged out"""
        for btn in self.nav_buttons:
            btn.config(state="disabled")
        self.login_btn.pack(side="bottom", pady=10)
        self.account_label.config(text="Not logged in")
        self.session.logout()
