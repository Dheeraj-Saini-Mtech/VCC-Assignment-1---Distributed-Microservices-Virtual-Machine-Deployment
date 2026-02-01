#!/usr/bin/env python3
from flask import Flask, jsonify
import requests

app = Flask(__name__)
VM2_URL = "http://192.168.1.15:5002"
VM3_URL = "http://192.168.1.16:5003"

@app.route("/")
def home():
    return "<h1>Orchestrator Service</h1><a href='/api/health/all'>Health Check</a>"

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "Orchestrator"})

@app.route("/api/health/all")
def health_all():
    try:
        return jsonify({
            "vm1": {"status": "healthy"},
            "vm2": requests.get(f"{VM2_URL}/api/health", timeout=5).json(),
            "vm3": requests.get(f"{VM3_URL}/api/health", timeout=5).json()
        })
    except: 
        return jsonify({"error": "Service unavailable"})

@app.route("/api/user/<int:uid>")
def get_user(uid):
    try:
        return requests.get(f"{VM2_URL}/api/users/{uid}", timeout=5).json()
    except:
        return {"error": "Service unavailable"}

@app.route("/api/product/<int:pid>")
def get_product(pid):
    try:
        return requests.get(f"{VM3_URL}/api/products/{pid}", timeout=5).json()
    except:
        return {"error": "Service unavailable"}

@app.route("/api/orchestrate/user-products/<int:uid>")
def orchestrate(uid):
    try:
        return {
            "user": requests.get(f"{VM2_URL}/api/users/{uid}", timeout=5).json(),
            "products": requests.get(f"{VM3_URL}/api/products", timeout=5).json()
        }
    except:
        return {"error": "Service unavailable"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
