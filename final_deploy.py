#!/usr/bin/env python3
import paramiko
import time

VMS = {
    "MyVM01": {"ip": "192.168.1.14", "user": "dheeraj1", "port": 5001},
    "MyVM2": {"ip": "192.168.1.15", "user": "dheeraj2", "port": 5002},
    "MyVM3": {"ip": "192.168.1.16", "user": "dheeraj3", "port": 5003}
}

PASSWORD = "Cyclone@1"

vm1_code = '''#!/usr/bin/env python3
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
'''

vm2_code = '''#!/usr/bin/env python3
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
'''

vm3_code = '''#!/usr/bin/env python3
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
'''

# Create files directly using echo on VMs
print("=== Deploying Microservices ===\n")

services_config = [
    ("MyVM01", "192.168.1.14", "dheeraj1", "vm1_orchestrator.py", vm1_code),
    ("MyVM2", "192.168.1.15", "dheeraj2", "vm2_user_service.py", vm2_code),
    ("MyVM3", "192.168.1.16", "dheeraj3", "vm3_product_service.py", vm3_code)
]

for vm_name, ip, user, filename, code in services_config:
    print(f"[{vm_name}] Deploying...")
    
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(ip, username=user, password=PASSWORD, timeout=10)
        
        # Create file using cat and heredoc
        escaped_code = code.replace('"', '\\"').replace('$', '\\$').replace('`', '\\`')
        create_file_cmd = f'cat > {filename} << \'EOF\'\n{code}\nEOF'
        
        stdin, stdout, stderr = ssh.exec_command(create_file_cmd)
        stdout.channel.recv_exit_status()
        time.sleep(1)
        
        # Make executable
        ssh.exec_command(f'chmod +x {filename}')
        time.sleep(0.5)
        
        # Start service in background
        ssh.exec_command(f'nohup python3 {filename} > service.log 2>&1 &')
        print(f"  ✓ Service started")
        
        ssh.close()
    except Exception as e:
        print(f"  ✗ Error: {e}")

print("\nWaiting 15 seconds for services to start...\n")
time.sleep(15)

print("=== Testing Services ===\n")
try:
    import urllib.request
    import json
    
    endpoints = [
        ("http://192.168.1.14:5001/api/health", "Orchestrator"),
        ("http://192.168.1.15:5002/api/health", "User Service"),
        ("http://192.168.1.16:5003/api/health", "Product Service"),
    ]
    
    for url, name in endpoints:
        try:
            response = urllib.request.urlopen(url, timeout=5)
            data = json.loads(response.read().decode())
            print(f"✓ {name}: {data}")
        except Exception as e:
            print(f"✗ {name}: Error - {str(e)[:60]}")
except Exception as e:
    print(f"Testing error: {e}")

print("\n" + "="*60)
print("Deployment Complete!")
print("="*60)
print("\nAccess your services:")
print("  http://192.168.1.14:5001           (Orchestrator)")
print("  http://192.168.1.14:5001/api/health/all (Health Check)")
print("  http://192.168.1.15:5002           (User Service)")
print("  http://192.168.1.16:5003           (Product Service)")
