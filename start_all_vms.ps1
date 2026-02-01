# PowerShell script to start all services on 3 VMs
# VM Configuration
$vms = @(
    @{Name = "MyVM01"; User = "dheeraj1"; Port = 5001; Service = "vm1_orchestrator.py"; LogFile = "orchestrator.log"},
    @{Name = "MyVM2";  User = "dheeraj2"; Port = 5002; Service = "vm2_user_service.py"; LogFile = "user_service.log"},
    @{Name = "MyVM3";  User = "dheeraj3"; Port = 5003; Service = "vm3_product_service.py"; LogFile = "product_service.log"}
)

$password = "*********"
$vm2_ip = "MyVM2"
$vm3_ip = "MyVM3"

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting Services on All VMs" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Start VM1 - Orchestrator (with environment variables for VM2 and VM3)
Write-Host "[1/3] Starting Orchestrator Service on MyVM01..." -ForegroundColor Yellow
$vm1Command = 'cd ~/ && export VM2_URL="http://{0}:5002" && export VM3_URL="http://{1}:5003" && nohup python3 vm1_orchestrator.py > orchestrator.log 2>&1 "&" && sleep 2 && ps aux | grep vm1_orchestrator' -f $vm2_ip, $vm3_ip

ssh -o StrictHostKeyChecking=no dheeraj1@MyVM01 $vm1Command
Write-Host "[OK] Orchestrator Service started on MyVM01:5001" -ForegroundColor Green
Write-Host ""

# Start VM2 - User Service
Write-Host "[2/3] Starting User Service on MyVM2..." -ForegroundColor Yellow
$vm2Command = 'cd ~/ && nohup python3 vm2_user_service.py > user_service.log 2>&1 "&" && sleep 2 && ps aux | grep vm2_user_service'

ssh -o StrictHostKeyChecking=no dheeraj2@MyVM2 $vm2Command
Write-Host "[OK] User Service started on MyVM2:5002" -ForegroundColor Green
Write-Host ""

# Start VM3 - Product Service
Write-Host "[3/3] Starting Product Service on MyVM3..." -ForegroundColor Yellow
$vm3Command = 'cd ~/ && nohup python3 vm3_product_service.py > product_service.log 2>&1 "&" && sleep 2 && ps aux | grep vm3_product_service'

ssh -o StrictHostKeyChecking=no dheeraj3@MyVM3 $vm3Command
Write-Host "[OK] Product Service started on MyVM3:5003" -ForegroundColor Green
Write-Host ""

Write-Host "================================" -ForegroundColor Cyan
Write-Host "All Services Started!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Service Status:" -ForegroundColor Cyan
Write-Host "  VM1 - Orchestrator: http://MyVM01:5001" -ForegroundColor White
Write-Host "  VM2 - User Service: http://MyVM2:5002" -ForegroundColor White
Write-Host "  VM3 - Product Service: http://MyVM3:5003" -ForegroundColor White
Write-Host ""
Write-Host "Test the system by opening:" -ForegroundColor Cyan
Write-Host "  http://MyVM01:5001" -ForegroundColor White
Write-Host ""
