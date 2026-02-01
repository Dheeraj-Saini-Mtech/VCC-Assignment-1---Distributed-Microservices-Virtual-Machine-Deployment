#!/usr/bin/env python3
"""
Complete Microservices Deployment Script
Installs dependencies, creates files, and runs services on all VMs
"""

import paramiko
import time
import sys
import os

# VM Configuration
VMS = {
    "MyVM01": {"ip": "192.168.1.14", "user": "dheeraj1", "port": 5001, "service": "Orchestrator"},
    "MyVM2": {"ip": "192.168.1.15", "user": "dheeraj2", "port": 5002, "service": "User Service"},
    "MyVM3": {"ip": "192.168.1.16", "user": "dheeraj3", "port": 5003, "service": "Product Service"}
}

PASSWORD = "Cyclone@1"

class SSHClient:
    def __init__(self, ip, user, password):
        self.ip = ip
        self.user = user
        self.password = password
        self.client = None
    
    def connect(self):
        """Connect to VM via SSH"""
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.client.connect(self.ip, username=self.user, password=self.password, timeout=10)
            print(f"✓ Connected to {self.user}@{self.ip}")
            return True
        except Exception as e:
            print(f"✗ Failed to connect to {self.user}@{self.ip}: {e}")
            return False
    
    def execute(self, command, description="", verbose=False):
        """Execute command on remote VM"""
        if not self.client:
            return None
        
        try:
            if description and verbose:
                print(f"  → {description}")
            stdin, stdout, stderr = self.client.exec_command(command)
            
            # Wait for command to complete
            exit_status = stdout.channel.recv_exit_status()
            
            output = stdout.read().decode('utf-8').strip()
            error = stderr.read().decode('utf-8').strip()
            
            if error and "warning" not in error.lower():
                if verbose:
                    print(f"    Error: {error[:100]}")
                return None
            
            if output and verbose:
                print(f"    {output[:200]}")
            return output
        except Exception as e:
            if verbose:
                print(f"  ✗ Command failed: {e}")
            return None
    
    def upload_file(self, local_path, remote_path, description=""):
        """Upload file to remote VM"""
        try:
            sftp = self.client.open_sftp()
            print(f"  → Uploading {description}...")
            sftp.put(local_path, remote_path)
            sftp.close()
            print(f"    ✓ Uploaded")
            return True
        except Exception as e:
            print(f"  ✗ Upload failed: {e}")
            return False
    
    def close(self):
        """Close SSH connection"""
        if self.client:
            self.client.close()

def install_dependencies():
    """Install required packages on all VMs"""
    print("\n" + "="*60)
    print("Installing Dependencies")
    print("="*60)
    
    install_commands = [
        ("sudo apt update", "Updating package lists"),
        ("sudo apt install -y python3-pip python3-dev build-essential", "Installing pip and build tools"),
        ("pip3 install --upgrade pip", "Upgrading pip"),
        ("pip3 install flask requests", "Installing Flask and Requests"),
    ]
    
    for vm_name, vm_config in VMS.items():
        print(f"\n[{vm_name}] {vm_config['ip']}")
        ssh = SSHClient(vm_config["ip"], vm_config["user"], PASSWORD)
        
        if ssh.connect():
            for cmd, desc in install_commands:
                ssh.execute(cmd, desc, verbose=False)
                time.sleep(0.5)
            ssh.close()
        else:
            print(f"  ✗ Cannot proceed with {vm_name}")

def create_microservice_files_local():
    """Create the microservice Python files locally"""
    print("\nCreating microservice files locally...")
    
    # Create VM1 Orchestrator
    vm1_code = '''#!/usr/bin/env python3
"""VM1 - Orchestrator Service"""
from flask import Flask, jsonify
import requests
import os

app = Flask(__name__)

VM2_URL = os.environ.get("VM2_URL", "http://192.168.1.15:5002")
VM3_URL = os.environ.get("VM3_URL", "http://192.168.1.16:5003")

@app.route("/", methods=["GET"])
def dashboard():
    return """
    <html>
        <head><title>Orchestrator Dashboard</title></head>
        <body style="font-family: Arial; margin: 20px;">
            <h1>Microservices Orchestrator (VM1)</h1>
            <h2>Available Endpoints:</h2>
            <ul>
                <li><a href="/api/health">Health Check (This Service)</a></li>
                <li><a href="/api/health/all">Health Check All Services</a></li>
                <li><a href="/api/user/1">Get User 1</a></li>
                <li><a href="/api/product/1">Get Product 1</a></li>
                <li><a href="/api/orchestrate/user-products/1">Get User + Products</a></li>
            </ul>
        </body>
    </html>
    """

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "Orchestrator"}), 200

@app.route("/api/health/all", methods=["GET"])
def health_all():
    try:
        vm2_health = requests.get(f"{VM2_URL}/api/health", timeout=5).json()
        vm3_health = requests.get(f"{VM3_URL}/api/health", timeout=5).json()
        return jsonify({
            "vm1": {"status": "healthy", "service": "Orchestrator"},
            "vm2": vm2_health,
            "vm3": vm3_health
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/user/<int:user_id>", methods=["GET"])
def get_user(user_id):
    try:
        response = requests.get(f"{VM2_URL}/api/users/{user_id}", timeout=5)
        return response.json(), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/product/<int:product_id>", methods=["GET"])
def get_product(product_id):
    try:
        response = requests.get(f"{VM3_URL}/api/products/{product_id}", timeout=5)
        return response.json(), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/orchestrate/user-products/<int:user_id>", methods=["GET"])
def orchestrate_user_products(user_id):
    try:
        user_response = requests.get(f"{VM2_URL}/api/users/{user_id}", timeout=5)
        products_response = requests.get(f"{VM3_URL}/api/products", timeout=5)
        
        return jsonify({
            "orchestrator": "VM1",
            "user": user_response.json(),
            "products": products_response.json()
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
'''
    
    # Create VM2 User Service
    vm2_code = '''#!/usr/bin/env python3
"""VM2 - User Service"""
from flask import Flask, jsonify

app = Flask(__name__)

USERS = {
    1: {"id": 1, "name": "Alice Johnson", "email": "alice@example.com", "preferences": {"category": "electronics"}},
    2: {"id": 2, "name": "Bob Smith", "email": "bob@example.com", "preferences": {"category": "books"}},
    3: {"id": 3, "name": "Charlie Brown", "email": "charlie@example.com", "preferences": {"category": "clothing"}},
    4: {"id": 4, "name": "Diana Prince", "email": "diana@example.com", "preferences": {"category": "electronics"}}
}

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "VM2-UserService",
        "total_users": len(USERS)
    }), 200

@app.route("/api/users", methods=["GET"])
def get_users():
    return jsonify(list(USERS.values())), 200

@app.route("/api/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    if user_id in USERS:
        return jsonify(USERS[user_id]), 200
    return jsonify({"error": "User not found"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=False)
'''
    
    # Create VM3 Product Service
    vm3_code = '''#!/usr/bin/env python3
"""VM3 - Product Service"""
from flask import Flask, jsonify

app = Flask(__name__)

PRODUCTS = {
    1: {"id": 1, "name": "Laptop Pro 15", "category": "electronics", "price": 1299.99},
    2: {"id": 2, "name": "Wireless Mouse", "category": "electronics", "price": 29.99},
    3: {"id": 3, "name": "USB-C Cable", "category": "electronics", "price": 9.99},
    4: {"id": 4, "name": "Monitor 27inch", "category": "electronics", "price": 399.99},
    5: {"id": 5, "name": "Python Book", "category": "books", "price": 49.99},
    6: {"id": 6, "name": "T-Shirt", "category": "clothing", "price": 19.99},
    7: {"id": 7, "name": "Jeans", "category": "clothing", "price": 69.99},
    8: {"id": 8, "name": "Sneakers", "category": "clothing", "price": 89.99}
}

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "VM3-ProductService",
        "total_products": len(PRODUCTS)
    }), 200

@app.route("/api/products", methods=["GET"])
def get_products():
    return jsonify(list(PRODUCTS.values())), 200

@app.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    if product_id in PRODUCTS:
        return jsonify(PRODUCTS[product_id]), 200
    return jsonify({"error": "Product not found"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=False)
'''
    
    # Write files locally
    base_path = r"c:\Users\Lenovo\OneDrive\Desktop\Mtech Assignments"
    
    with open(os.path.join(base_path, "vm1_orchestrator.py"), "w") as f:
        f.write(vm1_code)
    
    with open(os.path.join(base_path, "vm2_user_service.py"), "w") as f:
        f.write(vm2_code)
    
    with open(os.path.join(base_path, "vm3_product_service.py"), "w") as f:
        f.write(vm3_code)
    
    print("✓ vm1_orchestrator.py created")
    print("✓ vm2_user_service.py created")
    print("✓ vm3_product_service.py created")
    
    return base_path

def upload_and_start_services():
    """Upload microservice files and start them on all VMs"""
    print("\n" + "="*60)
    print("Deploying Microservices")
    print("="*60)
    
    base_path = r"c:\Users\Lenovo\OneDrive\Desktop\Mtech Assignments"
    
    files_to_upload = {
        "MyVM01": {"local": "vm1_orchestrator.py", "remote": "~/vm1_orchestrator.py"},
        "MyVM2": {"local": "vm2_user_service.py", "remote": "~/vm2_user_service.py"},
        "MyVM3": {"local": "vm3_product_service.py", "remote": "~/vm3_product_service.py"},
    }
    
    for vm_name, vm_config in VMS.items():
        print(f"\n[{vm_name}] {vm_config['ip']}")
        ssh = SSHClient(vm_config["ip"], vm_config["user"], PASSWORD)
        
        if ssh.connect():
            # Upload file
            if vm_name in files_to_upload:
                local_file = os.path.join(base_path, files_to_upload[vm_name]["local"])
                remote_file = files_to_upload[vm_name]["remote"]
                ssh.upload_file(local_file, remote_file, files_to_upload[vm_name]["local"])
            
            # Make executable
            ssh.execute(f"chmod +x ~/{list(files_to_upload[vm_name].values())[1].split('/')[-1]}", verbose=False)
            
            # Start service in background
            script_name = list(files_to_upload[vm_name].values())[1].split("/")[-1]
            print(f"  → Starting {vm_name} service...")
            ssh.execute(f"nohup python3 ~/{script_name} > ~/service.log 2>&1 &", verbose=False)
            time.sleep(1)
            
            # Verify it's running
            ssh.execute(f"ps aux | grep {script_name} | grep -v grep", "Checking if service is running", verbose=False)
            
            ssh.close()

def verify_deployment():
    """Verify all services are running and healthy"""
    print("\n" + "="*60)
    print("Verifying Deployment")
    print("="*60)
    
    import requests
    
    endpoints = {
        "192.168.1.14:5001": "Orchestrator",
        "192.168.1.15:5002": "User Service",
        "192.168.1.16:5003": "Product Service"
    }
    
    for endpoint, name in endpoints.items():
        try:
            response = requests.get(f"http://{endpoint}/api/health", timeout=5)
            if response.status_code == 200:
                print(f"✓ {name} ({endpoint}) - Running")
            else:
                print(f"✗ {name} ({endpoint}) - Status {response.status_code}")
        except Exception as e:
            print(f"✗ {name} ({endpoint}) - Error: {str(e)[:50]}")

def main():
    print("\n" + "="*60)
    print("Complete Microservices Deployment")
    print("="*60)
    print(f"Target VMs:")
    for vm_name, vm_config in VMS.items():
        print(f"  {vm_name}: {vm_config['ip']}:{vm_config['port']} ({vm_config['service']})")
    
    try:
        # Step 1: Install dependencies
        install_dependencies()
        time.sleep(2)
        
        # Step 2: Create local files
        create_microservice_files_local()
        time.sleep(1)
        
        # Step 3: Upload and start services
        upload_and_start_services()
        time.sleep(3)
        
        # Step 4: Verify deployment
        verify_deployment()
        
        print("\n" + "="*60)
        print("Deployment Complete!")
        print("="*60)
        print("\nAccess your services:")
        print("  Orchestrator Dashboard: http://192.168.1.14:5001")
        print("  Health Check All: http://192.168.1.14:5001/api/health/all")
        print("  User Service: http://192.168.1.15:5002")
        print("  Product Service: http://192.168.1.16:5003")
        
    except Exception as e:
        print(f"\n✗ Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
