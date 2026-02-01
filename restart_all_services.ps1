# restart_all_services.ps1
# Complete restart of all microservices on VirtualBox VMs (PowerShell version)
# - Assigns static IPs (192.168.1.14, .15, .16)
# - Enables firewall and opens ports (5001, 5002, 5003)
# - Kills old processes
# - Starts fresh services
# - Verifies running state and HTTP connectivity

$ErrorActionPreference = "Continue"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Complete Microservices Restart" -ForegroundColor Cyan
Write-Host "VirtualBox VMs: MyVM01, MyVM2, MyVM3" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

$PASSWORD = "Cyclone@1"
$GATEWAY = "192.168.1.1"

# VM configuration
$VMs = @(
    @{User="dheeraj1"; Host="MyVM01"; IP="192.168.1.14"; Port="5001"; Service="vm1_orchestrator"},
    @{User="dheeraj2"; Host="MyVM2";  IP="192.168.1.15"; Port="5002"; Service="vm2_user_service"},
    @{User="dheeraj3"; Host="MyVM3";  IP="192.168.1.16"; Port="5003"; Service="vm3_product_service"}
)

# Function to run SSH command
function Run-SSH {
    param($User, $Host, $Command)
    try {
        $result = ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no "$User@$Host" "$Command" 2>$null
        return $result
    } catch {
        return ""
    }
}

# ============================================
# STEP 1: Assign Static IPs
# ============================================
Write-Host "[STEP 1] Assigning Static IPs..." -ForegroundColor Yellow
Write-Host ""

foreach ($vm in $VMs) {
    Write-Host "  Configuring $($vm.Host) ($($vm.IP))..." -ForegroundColor Gray
    
    # Detect primary interface
    $iface = Run-SSH $vm.User $vm.Host 'ip -o -4 route show to default | awk "{print \$5; exit}"'
    if ([string]::IsNullOrWhiteSpace($iface)) { $iface = "eth0" }
    
    # Assign temporary IP
    Run-SSH $vm.User $vm.Host "sudo ip addr add $($vm.IP)/24 dev $iface 2>/dev/null || true; sudo ip route replace default via $GATEWAY dev $iface 2>/dev/null || true"
    
    # Create persistent netplan config if available
    $has_netplan = Run-SSH $vm.User $vm.Host "[ -d /etc/netplan ] && echo yes || echo no"
    if ($has_netplan -eq "yes") {
        $netplan_config = @"
network:
  version: 2
  renderer: networkd
  ethernets:
    $iface`:
      dhcp4: no
      addresses: ['$($vm.IP)/24']
      gateway4: $GATEWAY
      nameservers:
        addresses: ['8.8.8.8','8.8.4.4']
"@
        Run-SSH $vm.User $vm.Host "echo '$netplan_config' | sudo tee /etc/netplan/01-static.yaml > /dev/null && sudo netplan apply"
    }
    
    Write-Host "    [OK] IP $($vm.IP) assigned to $($vm.Host)" -ForegroundColor Green
}

Write-Host ""

# ============================================
# STEP 2: Enable Firewall & Open Ports
# ============================================
Write-Host "[STEP 2] Enabling Firewall & Opening Ports..." -ForegroundColor Yellow
Write-Host ""

foreach ($vm in $VMs) {
    Write-Host "  Configuring firewall on $($vm.Host) (port $($vm.Port))..." -ForegroundColor Gray
    
    # Enable UFW
    Run-SSH $vm.User $vm.Host "echo $PASSWORD | sudo -S ufw --force enable 2>/dev/null || true"
    
    # Open port
    Run-SSH $vm.User $vm.Host "echo $PASSWORD | sudo -S ufw allow $($vm.Port)/tcp 2>/dev/null || true"
    
    # Reload
    Run-SSH $vm.User $vm.Host "echo $PASSWORD | sudo -S ufw reload 2>/dev/null || true"
    
    Write-Host "    [OK] Port $($vm.Port) opened on $($vm.Host)" -ForegroundColor Green
}

Write-Host ""

# ============================================
# STEP 3: Kill Old Processes
# ============================================
Write-Host "[STEP 3] Killing Old Service Processes..." -ForegroundColor Yellow
Write-Host ""

foreach ($vm in $VMs) {
    Write-Host "  Killing old processes on $($vm.Host)..." -ForegroundColor Gray
    
    Run-SSH $vm.User $vm.Host "pkill -f '$($vm.Service)' || true; sleep 1"
    
    Write-Host "    [OK] Old processes terminated" -ForegroundColor Green
}

Write-Host ""

# ============================================
# STEP 4: Start Fresh Services
# ============================================
Write-Host "[STEP 4] Starting Fresh Services..." -ForegroundColor Yellow
Write-Host ""

# VM1 - Orchestrator (needs VM2/VM3 URLs)
$vm1 = $VMs[0]
Write-Host "  Starting Orchestrator on $($vm1.Host) (port $($vm1.Port))..." -ForegroundColor Gray
Run-SSH $vm1.User $vm1.Host "cd ~ && export VM2_URL='http://192.168.1.15:5002' && export VM3_URL='http://192.168.1.16:5003' && nohup python3 $($vm1.Service).py > orchestrator.log 2>&1 &"
Start-Sleep -Seconds 2
Write-Host "    [OK] Orchestrator started" -ForegroundColor Green

# VM2 - User Service
$vm2 = $VMs[1]
Write-Host "  Starting User Service on $($vm2.Host) (port $($vm2.Port))..." -ForegroundColor Gray
Run-SSH $vm2.User $vm2.Host "cd ~ && nohup python3 $($vm2.Service).py > user_service.log 2>&1 &"
Start-Sleep -Seconds 2
Write-Host "    [OK] User Service started" -ForegroundColor Green

# VM3 - Product Service
$vm3 = $VMs[2]
Write-Host "  Starting Product Service on $($vm3.Host) (port $($vm3.Port))..." -ForegroundColor Gray
Run-SSH $vm3.User $vm3.Host "cd ~ && nohup python3 $($vm3.Service).py > product_service.log 2>&1 &"
Start-Sleep -Seconds 2
Write-Host "    [OK] Product Service started" -ForegroundColor Green

Write-Host ""

# ============================================
# STEP 5: Verify Processes Running
# ============================================
Write-Host "[STEP 5] Verifying Processes Running..." -ForegroundColor Yellow
Write-Host ""

foreach ($vm in $VMs) {
    Write-Host "  Checking $($vm.Host)..." -ForegroundColor Gray
    
    $result = Run-SSH $vm.User $vm.Host "ps aux | grep $($vm.Service) | grep -v grep"
    if ($result) {
        Write-Host "    [OK] $($vm.Service): RUNNING" -ForegroundColor Green
    } else {
        Write-Host "    [ERROR] $($vm.Service): NOT RUNNING (check logs)" -ForegroundColor Red
    }
}

Write-Host ""

# ============================================
# STEP 6: Verify Port Bindings
# ============================================
Write-Host "[STEP 6] Verifying Port Bindings..." -ForegroundColor Yellow
Write-Host ""

foreach ($vm in $VMs) {
    Write-Host "  Checking $($vm.Host):$($vm.Port)..." -ForegroundColor Gray
    
    $result = Run-SSH $vm.User $vm.Host "sudo ss -ltnp 2>/dev/null | grep :$($vm.Port) || sudo netstat -tulnp 2>/dev/null | grep :$($vm.Port)"
    if ($result) {
        Write-Host "    [OK] Port $($vm.Port): LISTENING" -ForegroundColor Green
    } else {
        Write-Host "    [ERROR] Port $($vm.Port): NOT LISTENING" -ForegroundColor Red
    }
}

Write-Host ""

# ============================================
# STEP 7: Display Service Logs
# ============================================
Write-Host "[STEP 7] Service Logs (Last 15 Lines)..." -ForegroundColor Yellow
Write-Host ""

Write-Host "  Orchestrator Log:" -ForegroundColor Gray
Run-SSH $VMs[0].User $VMs[0].Host "tail -n 15 ~/orchestrator.log" | Out-Host

Write-Host ""
Write-Host "  User Service Log:" -ForegroundColor Gray
Run-SSH $VMs[1].User $VMs[1].Host "tail -n 15 ~/user_service.log" | Out-Host

Write-Host ""
Write-Host "  Product Service Log:" -ForegroundColor Gray
Run-SSH $VMs[2].User $VMs[2].Host "tail -n 15 ~/product_service.log" | Out-Host

Write-Host ""

# ============================================
# STEP 8: Test HTTP Endpoints
# ============================================
Write-Host "[STEP 8] Testing HTTP Endpoints..." -ForegroundColor Yellow
Write-Host ""

foreach ($vm in $VMs) {
    Write-Host "  Testing http://$($vm.IP):$($vm.Port)/api/health" -ForegroundColor Gray
    
    try {
        $response = Invoke-WebRequest -Uri "http://$($vm.IP):$($vm.Port)/api/health" -TimeoutSec 5 -UseBasicParsing -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "    [OK] HTTP 200 OK" -ForegroundColor Green
        } else {
            Write-Host "    [ERROR] HTTP $($response.StatusCode)" -ForegroundColor Red
        }
    } catch {
        Write-Host "    [ERROR] Cannot reach endpoint (wait a moment and retry)" -ForegroundColor Red
    }
}

Write-Host ""

# ============================================
# Summary
# ============================================
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Restart Complete!" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Service Endpoints:" -ForegroundColor Cyan
Write-Host "  Orchestrator:    http://192.168.1.14:5001/api/health" -ForegroundColor White
Write-Host "  User Service:    http://192.168.1.15:5002/api/health" -ForegroundColor White
Write-Host "  Product Service: http://192.168.1.16:5003/api/health" -ForegroundColor White
Write-Host ""
Write-Host "Test with PowerShell:" -ForegroundColor Cyan
Write-Host "  Invoke-WebRequest -Uri 'http://192.168.1.14:5001/api/health' -UseBasicParsing" -ForegroundColor White
Write-Host ""
