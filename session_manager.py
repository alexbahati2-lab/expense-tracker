# session_manager.py
class SessionManager:
    def __init__(self):
        self.user = None  # store dict like {"username": ..., "type": ...}

    def login(self, username, user_type):
        self.user = {"username": username, "type": user_type}

    def logout(self):
        self.user = None

    def is_authenticated(self):
        return self.user is not None

    def get_user(self):
        return self.user
