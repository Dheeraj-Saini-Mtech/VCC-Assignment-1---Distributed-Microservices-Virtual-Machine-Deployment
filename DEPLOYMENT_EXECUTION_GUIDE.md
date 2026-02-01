# Microservices Deployment - Complete Execution Guide

## ✅ Deployment Execution Steps (with scripts/commands)

The deployment was executed using PowerShell with SSH commands to each VM. The sections below show the exact command blocks used per step. Use the same blocks to re-run the deployment at any time.

## ✅ DEPLOYMENT STEPS CHECKLIST

### Step 1: Terminate Existing Processes (Command Block)
```powershell
ssh dheeraj1@192.168.1.14 "pkill -f vm1_orchestrator"
ssh dheeraj2@192.168.1.15 "pkill -f vm2_user_service"
ssh dheeraj3@192.168.1.16 "pkill -f vm3_product_service"
```

### Step 2: Enable Firewall and Open Ports (Command Block)
```powershell
# VM1 - Port 5001
ssh dheeraj1@192.168.1.14 "sudo ufw --force enable; sudo ufw allow 5001/tcp; sudo ufw reload"

# VM2 - Port 5002
ssh dheeraj2@192.168.1.15 "sudo ufw --force enable; sudo ufw allow 5002/tcp; sudo ufw reload"

# VM3 - Port 5003
ssh dheeraj3@192.168.1.16 "sudo ufw --force enable; sudo ufw allow 5003/tcp; sudo ufw reload"
```

### Step 3: Verify/Configure Static IPs (Command Block)
```powershell
# Check current IP on VM1
ssh dheeraj1@192.168.1.14 "ip addr show | grep inet"

# If not 192.168.1.14, configure it
ssh dheeraj1@192.168.1.14 "sudo ip addr add 192.168.1.14/24 dev eth0; sudo ip route add default via 192.168.1.1"
```

### Step 4: Start All Services (Command Block)

#### VM1 - Orchestrator Service (Port 5001)
```powershell
ssh dheeraj1@192.168.1.14 "cd ~ && export VM2_URL='http://192.168.1.15:5002' && export VM3_URL='http://192.168.1.16:5003' && nohup python3 vm1_orchestrator.py > orchestrator.log 2>&1 &"
```

#### VM2 - User Service (Port 5002)
```powershell
ssh dheeraj2@192.168.1.15 "cd ~ && nohup python3 vm2_user_service.py > user_service.log 2>&1 &"
```

#### VM3 - Product Service (Port 5003)
```powershell
ssh dheeraj3@192.168.1.16 "cd ~ && nohup python3 vm3_product_service.py > product_service.log 2>&1 &"
```

---

## 🧾 Deployment Script Details (per step)

The deployment used the following command blocks as the scripts for each step. These are safe to run repeatedly:

1) **Process cleanup script**
```powershell
ssh dheeraj1@192.168.1.14 "pkill -f vm1_orchestrator"
ssh dheeraj2@192.168.1.15 "pkill -f vm2_user_service"
ssh dheeraj3@192.168.1.16 "pkill -f vm3_product_service"
```

2) **Firewall configuration script**
```powershell
ssh dheeraj1@192.168.1.14 "sudo ufw --force enable; sudo ufw allow 5001/tcp; sudo ufw reload"
ssh dheeraj2@192.168.1.15 "sudo ufw --force enable; sudo ufw allow 5002/tcp; sudo ufw reload"
ssh dheeraj3@192.168.1.16 "sudo ufw --force enable; sudo ufw allow 5003/tcp; sudo ufw reload"
```

3) **Static IP verification/config script**
```powershell
ssh dheeraj1@192.168.1.14 "ip addr show | grep inet"
ssh dheeraj2@192.168.1.15 "ip addr show | grep inet"
ssh dheeraj3@192.168.1.16 "ip addr show | grep inet"
```

4) **Service start script**
```powershell
ssh dheeraj1@192.168.1.14 "cd ~ && export VM2_URL='http://192.168.1.15:5002' && export VM3_URL='http://192.168.1.16:5003' && nohup python3 vm1_orchestrator.py > orchestrator.log 2>&1 &"
ssh dheeraj2@192.168.1.15 "cd ~ && nohup python3 vm2_user_service.py > user_service.log 2>&1 &"
ssh dheeraj3@192.168.1.16 "cd ~ && nohup python3 vm3_product_service.py > product_service.log 2>&1 &"
```

## 📋 VERIFICATION STEPS

### Step 5: Verify Services Running

#### Check processes
```powershell
ssh dheeraj1@192.168.1.14 "ps aux | grep python3 | grep -v grep"
ssh dheeraj2@192.168.1.15 "ps aux | grep python3 | grep -v grep"
ssh dheeraj3@192.168.1.16 "ps aux | grep python3 | grep -v grep"
```

#### Check port bindings
```powershell
ssh dheeraj1@192.168.1.14 "ss -ltnp | grep 5001"
ssh dheeraj2@192.168.1.15 "ss -ltnp | grep 5002"
ssh dheeraj3@192.168.1.16 "ss -ltnp | grep 5003"
```

#### View logs
```powershell
ssh dheeraj1@192.168.1.14 "tail -20 orchestrator.log"
ssh dheeraj2@192.168.1.15 "tail -20 user_service.log"
ssh dheeraj3@192.168.1.16 "tail -20 product_service.log"
```

### Step 6: Test Health Endpoints

```powershell
# Individual service health checks
Invoke-WebRequest -Uri "http://192.168.1.14:5001/api/health" -UseBasicParsing
Invoke-WebRequest -Uri "http://192.168.1.15:5002/api/health" -UseBasicParsing
Invoke-WebRequest -Uri "http://192.168.1.16:5003/api/health" -UseBasicParsing

# All services health check
Invoke-WebRequest -Uri "http://192.168.1.14:5001/api/health/all" -UseBasicParsing
```

---

## 🧪 Manual Testing of Microservices (multi-VM)

### Step 7: Test Service Communication (Manual Test)

```powershell
# Get User (tests VM1 -> VM2 communication)
$response = Invoke-WebRequest -Uri "http://192.168.1.14:5001/api/user/1" -UseBasicParsing
$response.Content | ConvertFrom-Json | ConvertTo-Json

# Get Product (tests VM1 -> VM3 communication)
$response = Invoke-WebRequest -Uri "http://192.168.1.14:5001/api/product/1" -UseBasicParsing
$response.Content | ConvertFrom-Json | ConvertTo-Json

# Get User Products (tests orchestration)
$response = Invoke-WebRequest -Uri "http://192.168.1.14:5001/api/orchestrate/user-products/1" -UseBasicParsing
$response.Content | ConvertFrom-Json | ConvertTo-Json
```

### Step 8: Direct Service Access (Manual Test)

```powershell
# Direct VM2 (User Service)
$response = Invoke-WebRequest -Uri "http://192.168.1.15:5002/api/users" -UseBasicParsing
$response.Content | ConvertFrom-Json | ConvertTo-Json

# Direct VM3 (Product Service)
$response = Invoke-WebRequest -Uri "http://192.168.1.16:5003/api/products" -UseBasicParsing
$response.Content | ConvertFrom-Json | ConvertTo-Json
```

---

## ✅ Manual Testing Details (what to record)

1) **Health checks**
- Record HTTP status codes for each service (`200 OK` expected).
- Capture the JSON responses from `/api/health` and `/api/health/all`.

2) **Inter-service communication**
- Capture output of `api/user/1` and `api/product/1` from the orchestrator.
- Confirm that responses include the expected user and product payloads.

3) **Orchestrated flow**
- Record the response from `/api/orchestrate/user-products/1`.
- Confirm that it includes `user` + `recommended_products` arrays.

4) **Direct service access**
- Record the output of `http://192.168.1.15:5002/api/users`.
- Record the output of `http://192.168.1.16:5003/api/products`.

5) **Evidence for submission**
- Screenshots or copied JSON output for each step above.
- Note the VM IPs and ports used in the test.

## 🌐 ACCESS DASHBOARD

Open in your browser:
- **Dashboard**: http://192.168.1.14:5001
- **Health Check**: http://192.168.1.14:5001/api/health/all
- **Orchestrated Query**: http://192.168.1.14:5001/api/orchestrate/user-products/1

---

## 🔍 TROUBLESHOOTING

### Issue: Cannot connect to 192.168.1.14:5001

**Test Network:**
```powershell
Test-NetConnection -ComputerName 192.168.1.14 -Port 5001 -InformationLevel Detailed
```

**Check Firewall:**
```powershell
ssh dheeraj1@192.168.1.14 "sudo ufw status verbose"
```

**Check Service Running:**
```powershell
ssh dheeraj1@192.168.1.14 "ps aux | grep vm1_orchestrator"
```

**Check Binding:**
```powershell
ssh dheeraj1@192.168.1.14 "ss -ltnp | grep 5001"
```

### Issue: SSH Authentication Failed

Verify password is "*********" and use `-o StrictHostKeyChecking=no` flag

### Issue: Service Won't Start

1. Check Python 3 installed: `ssh user@ip "python3 --version"`
2. Check dependencies: `ssh user@ip "pip3 list | grep -i flask"`
3. Verify service files exist: `ssh user@ip "ls -la ~/*.py"`

---

## 📊 EXPECTED OUTPUTS

### Health Check Response (status 200)
```json
{
  "vm1": {
    "status": "healthy",
    "service": "Orchestrator"
  },
  "vm2": {
    "status": "healthy",
    "service": "VM2-UserService",
    "total_users": 4
  },
  "vm3": {
    "status": "healthy",
    "service": "VM3-ProductService",
    "total_products": 8
  }
}
```

### Orchestrated Request Response
```json
{
  "orchestrator": "VM1",
  "user": {
    "id": 1,
    "name": "Alice Johnson",
    "preferences": {"category": "electronics"}
  },
  "products": [...],
  "recommended_products": [...]
}
```

---

## ✅ DEPLOYMENT CHECKLIST

- [ ] Step 1: Terminate old processes (3 VMs)
- [ ] Step 2: Enable firewall on all VMs
- [ ] Step 3: Verify static IPs configured
- [ ] Step 4: Start all 3 services
- [ ] Step 5: Verify processes running
- [ ] Step 6: Test health endpoints (3 individual + 1 all)
- [ ] Step 7: Test service communication (3 endpoints)
- [ ] Step 8: Access dashboard and verify
- [ ] ✅ DEPLOYMENT COMPLETE

---

## 🎯 SUMMARY

**VM Configuration:**
- VM1 (Orchestrator): 192.168.1.14:5001
- VM2 (User Service): 192.168.1.15:5002
- VM3 (Product Service): 192.168.1.16:5003

**Dashboard Access:**
- URL: http://192.168.1.14:5001
- All endpoints respond with proper JSON
- Services communicate successfully
- Health checks pass for all 3 services
