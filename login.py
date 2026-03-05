
import tkinter as tk
from tkinter import ttk, messagebox
from database import create_user, authenticate_user

class LoginScreen:
    def __init__(self, parent, show_screen_callback, update_sidebar_callback, session):
        self.parent = parent
        self.show_screen_callback = show_screen_callback
        self.update_sidebar_callback = update_sidebar_callback
        self.session = session

        self.frame = tk.Frame(self.parent, bg="#f0f2f5")
        self.frame.pack(fill="both", expand=True, padx=40, pady=40)

        tk.Label(
            self.frame, text="🔐 Welcome to Expense Tracker",
            font=("Arial", 20, "bold"), bg="#f0f2f5", fg="#333"
        ).pack(pady=15)

        self.notebook = ttk.Notebook(self.frame)
        self.notebook.pack(fill="both", expand=True, pady=10)

        self.login_tab = tk.Frame(self.notebook, bg="white")
        self.signup_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.login_tab, text="Login")
        self.notebook.add(self.signup_tab, text="Signup")

        self.build_login_tab()
        self.build_signup_tab()

    # ---------------- LOGIN ----------------
    def build_login_tab(self):
        tk.Label(self.login_tab, text="Username:", bg="white").pack(pady=5)
        self.login_username = tk.Entry(self.login_tab)
        self.login_username.pack(pady=5)

        tk.Label(self.login_tab, text="Password:", bg="white").pack(pady=5)
        self.login_password = tk.Entry(self.login_tab, show="*")
        self.login_password.pack(pady=5)

        tk.Label(self.login_tab, text="Login As:", bg="white").pack(pady=5)
        self.login_type = tk.StringVar(value="personal")
        tk.Radiobutton(self.login_tab, text="Personal", variable=self.login_type, value="personal", bg="white").pack()
        tk.Radiobutton(self.login_tab, text="Business", variable=self.login_type, value="business", bg="white").pack()

        tk.Button(self.login_tab, text="Login", bg="#28a745", fg="white", command=self.handle_login).pack(pady=10)

    # ---------------- SIGNUP ----------------
    def build_signup_tab(self):
        tk.Label(self.signup_tab, text="Choose Username:", bg="white").pack(pady=5)
        self.signup_username = tk.Entry(self.signup_tab)
        self.signup_username.pack(pady=5)

        tk.Label(self.signup_tab, text="Choose Password:", bg="white").pack(pady=5)
        self.signup_password = tk.Entry(self.signup_tab, show="*")
        self.signup_password.pack(pady=5)

        tk.Label(self.signup_tab, text="Signup As:", bg="white").pack(pady=5)
        self.signup_type = tk.StringVar(value="personal")
        tk.Radiobutton(self.signup_tab, text="Personal", variable=self.signup_type, value="personal", bg="white").pack()
        tk.Radiobutton(self.signup_tab, text="Business", variable=self.signup_type, value="business", bg="white").pack()

        tk.Button(self.signup_tab, text="Create Account", bg="#007bff", fg="white", command=self.handle_signup).pack(pady=10)

    # ---------------- HANDLERS ----------------
    def handle_login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()
        user_type = self.login_type.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        if authenticate_user(username, password):
            # ✅ Use session.login instead of set_user
            self.session.login(username, user_type)
            messagebox.showinfo("Success", f"Welcome back, {username} ({user_type})!")
            self.update_sidebar_callback(username, user_type)
            self.show_screen_callback("dashboard")
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")

    def handle_signup(self):
        username = self.signup_username.get().strip()
        password = self.signup_password.get().strip()
        user_type = self.signup_type.get()

        if not username or not password:
            messagebox.showerror("Error", "Username and password are required")
            return

        if create_user(username, password):
            self.session.login(username, user_type)  # ✅ same here
            messagebox.showinfo("Success", f"Account created for {username} ({user_type}). You are now logged in.")
            self.update_sidebar_callback(username, user_type)
            self.show_screen_callback("dashboard")
        else:
            messagebox.showerror("Error", "Username already exists, please choose another.")
