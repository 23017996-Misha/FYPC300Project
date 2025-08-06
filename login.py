# login.py
import json
import os

USER_DB = "users.json"

def load_users():
    if not os.path.exists(USER_DB):
        with open(USER_DB, "w") as f:
            json.dump({}, f)
    with open(USER_DB, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_DB, "w") as f:
        json.dump(users, f, indent=4)

def register_user(username, password, role):
    users = load_users()
    if username in users:
        return "❌ Username already exists!"
    users[username] = {"password": password, "role": role}
    save_users(users)
    return "✅ Registered successfully!"

def login_user(username, password):
    users = load_users()
    if username in users and users[username]["password"] == password:
        return f"✅ Login successful as {users[username]['role']}", users[username]["role"]
    return "❌ Invalid username or password", None
