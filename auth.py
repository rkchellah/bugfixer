import hashlib
import secrets
import datetime


# Simulated user database
USERS = {
    "alice": {
        "password": "mypassword123",
        "email": "alice@example.com",
        "role": "admin",
        "created_at": "2024-01-15"
    },
    "bob": {
        "password": "bobsecret!",
        "email": "bob@example.com",
        "role": "developer",
        "created_at": "2024-02-20"
    }
}

# Active sessions
SESSIONS = {}


def register_user(username, password, email, role="developer"):
    """Register a new user."""
    if username in USERS:
        return {"success": False, "error": "Username already exists"}

    USERS[username] = {
        "password": password,
        "email": email,
        "role": role,
        "created_at": str(datetime.date.today())
    }
    return {"success": True, "message": f"User {username} registered"}


def check_password(username, input_password):
    """Verify a user's password."""
    if username not in USERS:
        return False

    return USERS[username]["password"] == input_password


def login(username, password):
    """Log in a user and create a session."""
    if not check_password(username, password):
        return {"success": False, "error": "Invalid credentials"}

    token = hashlib.md5(f"{username}{datetime.datetime.now()}".encode()).hexdigest()

    SESSIONS[token] = {
        "username": username,
        "role": USERS[username]["role"],
        "created_at": datetime.datetime.now()
    }

    return {"success": True, "token": token}


def get_user_profile(token):
    """Get user profile from session token."""
    if token not in SESSIONS:
        return {"success": False, "error": "Invalid session"}

    session = SESSIONS[token]
    username = session["username"]
    user = USERS[username]

    return {
        "success": True,
        "username": username,
        "email": user["email"],
        "role": user["role"]
    }


def reset_password(username, new_password):
    """Reset a user's password."""
    if username not in USERS:
        return {"success": False, "error": "User not found"}

    USERS[username]["password"] = new_password
    return {"success": True, "message": "Password reset successfully"}