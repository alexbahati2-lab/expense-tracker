import sqlite3
import hashlib

DB_NAME = "tracker.db"

# ✅ Get connection
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    return conn

# ✅ Hash passwords for security
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# ✅ Migration (ensure missing columns exist)
def migrate_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(transactions)")
    cols = [row[1] for row in cursor.fetchall()]

    if "username" not in cols:
        cursor.execute("ALTER TABLE transactions ADD COLUMN username TEXT NOT NULL DEFAULT 'guest'")
    if "user_type" not in cols:
        cursor.execute("ALTER TABLE transactions ADD COLUMN user_type TEXT DEFAULT 'personal'")

    conn.commit()
    conn.close()

# ✅ Initialize database
def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Transactions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT DEFAULT CURRENT_TIMESTAMP,
            notes TEXT,
            username TEXT NOT NULL,
            user_type TEXT DEFAULT 'personal'
        )
    """)

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

    # ✅ Run migration
    migrate_db()

# ✅ User management
def create_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (username, password)
            VALUES (?, ?)
        """, (username, hash_password(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def authenticate_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id FROM users WHERE username=? AND password=?
    """, (username, hash_password(password)))
    user = cursor.fetchone()
    conn.close()
    return user is not None

# ✅ Add transaction
def add_transaction(tx_type, category, amount, username, date=None, notes="", user_type="personal"):
    conn = get_connection()
    cursor = conn.cursor()
    if date:
        cursor.execute("""
            INSERT INTO transactions (type, category, amount, date, notes, username, user_type)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (tx_type, category, amount, date, notes, username, user_type))
    else:
        cursor.execute("""
            INSERT INTO transactions (type, category, amount, notes, username, user_type)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (tx_type, category, amount, notes, username, user_type))
    conn.commit()
    conn.close()

# ✅ Get overall summary
def get_summary(username=None):
    conn = get_connection()
    cursor = conn.cursor()

    if username:
        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='income' AND username=?", (username,))
        total_income = cursor.fetchone()[0] or 0

        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='expense' AND username=?", (username,))
        total_expenses = cursor.fetchone()[0] or 0
    else:
        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='income'")
        total_income = cursor.fetchone()[0] or 0

        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='expense'")
        total_expenses = cursor.fetchone()[0] or 0

    conn.close()
    return total_income, total_expenses, total_income - total_expenses

# ✅ Get category summary
def get_category_summary(type_, username=None):
    conn = get_connection()
    cursor = conn.cursor()

    if username:
        cursor.execute("""
            SELECT category, SUM(amount) 
            FROM transactions 
            WHERE type=? AND username=? 
            GROUP BY category
        """, (type_, username))
    else:
        cursor.execute("""
            SELECT category, SUM(amount) 
            FROM transactions 
            WHERE type=? 
            GROUP BY category
        """, (type_,))

    rows = cursor.fetchall()
    conn.close()
    return rows

# ✅ Get transactions
def get_transactions(tx_type=None, username=None):
    conn = get_connection()
    cursor = conn.cursor()

    if tx_type and username:
        cursor.execute("""
            SELECT id, category, amount, date, notes, user_type
            FROM transactions
            WHERE type=? AND username=?
            ORDER BY date DESC
        """, (tx_type, username))
    elif tx_type:
        cursor.execute("""
            SELECT id, category, amount, date, notes, user_type
            FROM transactions
            WHERE type=?
            ORDER BY date DESC
        """, (tx_type,))
    elif username:
        cursor.execute("""
            SELECT id, type, category, amount, date, notes, user_type
            FROM transactions
            WHERE username=?
            ORDER BY date DESC
        """, (username,))
    else:
        cursor.execute("""
            SELECT id, type, category, amount, date, notes, user_type
            FROM transactions
            ORDER BY date DESC
        """)
    rows = cursor.fetchall()
    conn.close()
    return rows

# ✅ Income helpers
def add_income(category, amount, username, date=None, notes="", user_type="personal"):
    add_transaction("income", category, amount, username, date, notes, user_type)

def get_all_income(username=None):
    return get_transactions("income", username=username)

# ✅ Expense helpers
def add_expense(category, amount, username, date=None, notes="", user_type="personal"):
    add_transaction("expense", category, amount, username, date, notes, user_type)

def get_all_expenses(username=None):
    return get_transactions("expense", username=username)

# ✅ Daily summary
def get_daily_summary(username=None):
    conn = get_connection()
    cursor = conn.cursor()

    if username:
        cursor.execute("""
            SELECT date(date) as day,
                   SUM(CASE WHEN type='income' THEN amount ELSE 0 END) as total_income,
                   SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) as total_expenses,
                   SUM(CASE WHEN type='income' THEN amount ELSE 0 END) -
                   SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) as net_balance
            FROM transactions
            WHERE username=?
            GROUP BY day
            ORDER BY day DESC
        """, (username,))
    else:
        cursor.execute("""
            SELECT date(date) as day,
                   SUM(CASE WHEN type='income' THEN amount ELSE 0 END) as total_income,
                   SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) as total_expenses,
                   SUM(CASE WHEN type='income' THEN amount ELSE 0 END) -
                   SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) as net_balance
            FROM transactions
            GROUP BY day
            ORDER BY day DESC
        """)
    
    rows = cursor.fetchall()
    conn.close()
    return rows

# ✅ Init DB on import
init_db()
