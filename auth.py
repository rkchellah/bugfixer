import hashlib
import hmac
import secrets
import datetime


_ITERATIONS = 100_000


def hash_password(password, salt=None):
    """Return a PBKDF2-HMAC-SHA256 hash and the salt used to create it."""
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), _ITERATIONS
    )
    return hashed.hex(), salt


# Simulated user database. Passwords are stored as salted hashes.
USERS = {
    "alice": {
        "password": "1d4bd73730ecdc6626831ce689c713992de3e82bb0fb334d153efe99f40925bb",
        "salt": "a1b2c3d4e5f6789012345678abcdef01",
        "email": "alice@example.com",
        "role": "admin",
        "created_at": "2024-01-15",
    },
    "bob": {
        "password": "4826c950e1800b03fa2a7fa5e4bc03e969ad59e14a76dccaee4b9ffc03ef6bb2",
        "salt": "fedcba9876543210abcdef0123456789",
        "email": "bob@example.com",
        "role": "developer",
        "created_at": "2024-02-20",
    },
}

# Active sessions
SESSIONS = {}


def register_user(username, password, email, role="developer"):
    """Register a new user."""
    if username in USERS:
        return {"success": False, "error": "Username already exists"}

    hashed_password, salt = hash_password(password)
    USERS[username] = {
        "password": hashed_password,
        "salt": salt,
        "email": email,
        "role": role,
        "created_at": str(datetime.date.today()),
    }
    return {"success": True, "message": f"User {username} registered"}


def check_password(username, input_password):
    """Verify a user's password."""
    if username not in USERS:
        return False

    user = USERS[username]
    salt = user.get("salt")
    if not salt:
        return False

    hashed_input, _ = hash_password(input_password, salt)
    return hmac.compare_digest(user["password"], hashed_input)


def login(username, password):
    """Log in a user and create a session."""
    if not check_password(username, password):
        return {"success": False, "error": "Invalid credentials"}

    token = hashlib.md5(f"{username}{datetime.datetime.now()}".encode()).hexdigest()

    SESSIONS[token] = {
        "username": username,
        "role": USERS[username]["role"],
        "created_at": datetime.datetime.now(),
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
        "role": user["role"],
    }


def reset_password(username, new_password):
    """Reset a user's password."""
    if username not in USERS:
        return {"success": False, "error": "User not found"}

    hashed_password, salt = hash_password(new_password)
    USERS[username]["password"] = hashed_password
    USERS[username]["salt"] = salt
    return {"success": True, "message": "Password reset successfully"}
