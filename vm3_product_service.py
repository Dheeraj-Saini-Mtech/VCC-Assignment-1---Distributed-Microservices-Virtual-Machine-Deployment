#!/usr/bin/env python3
from flask import Flask, jsonify

app = Flask(__name__)
PRODUCTS = {
    1: {"id": 1, "name": "Laptop", "price": 1299.99},
    2: {"id": 2, "name": "Mouse", "price": 29.99},
    3: {"id": 3, "name": "Cable", "price": 9.99},
    4: {"id": 4, "name": "Monitor", "price": 399.99},
    5: {"id": 5, "name": "Book", "price": 49.99},
    6: {"id": 6, "name": "T-Shirt", "price": 19.99},
    7: {"id": 7, "name": "Jeans", "price": 69.99},
    8: {"id": 8, "name": "Sneakers", "price": 89.99}
}

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "ProductService", "products": len(PRODUCTS)})

@app.route("/api/products")
def get_products():
    return jsonify(list(PRODUCTS.values()))

@app.route("/api/products/<int:pid>")
def get_product(pid):
    return jsonify(PRODUCTS.get(pid, {"error": "Not found"}))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003)
