#!/usr/bin/env python3
from flask import Flask, jsonify

app = Flask(__name__)
USERS = {
    1: {"id": 1, "name": "Alice Johnson", "email": "alice@example.com"},
    2: {"id": 2, "name": "Bob Smith", "email": "bob@example.com"},
    3: {"id": 3, "name": "Charlie Brown", "email": "charlie@example.com"},
    4: {"id": 4, "name": "Diana Prince", "email": "diana@example.com"}
}

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "UserService", "users": len(USERS)})

@app.route("/api/users")
def get_users():
    return jsonify(list(USERS.values()))

@app.route("/api/users/<int:uid>")
def get_user(uid):
    return jsonify(USERS.get(uid, {"error": "Not found"}))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)
