# PowerShell script to check if services are running on each VM

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Service Status Check" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check VM1 - Orchestrator
Write-Host "[CHECK 1] VM1 (MyVM01) - Orchestrator Service" -ForegroundColor Yellow
Write-Host "Command: ps aux | grep vm1_orchestrator" -ForegroundColor Gray
try {
    $result = ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 dheeraj1@MyVM01 "ps aux | grep 'vm1_orchestrator' | grep -v grep"
    if ($result) {
        Write-Host "Status: RUNNING" -ForegroundColor Green
        Write-Host "Process: $result" -ForegroundColor Green
    } else {
        Write-Host "Status: NOT RUNNING" -ForegroundColor Red
    }
} catch {
    Write-Host "ERROR: Cannot SSH to MyVM01" -ForegroundColor Red
    Write-Host "Details: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Check VM1 - Log file
Write-Host "Checking orchestrator.log:" -ForegroundColor Yellow
try {
    $log = ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 dheeraj1@MyVM01 "tail -10 orchestrator.log 2>/dev/null || echo 'Log file not found'"
    Write-Host $log -ForegroundColor White
} catch {
    Write-Host "ERROR: Cannot read log file" -ForegroundColor Red
}
Write-Host ""

# Check VM2 - User Service
Write-Host "[CHECK 2] VM2 (MyVM2) - User Service" -ForegroundColor Yellow
Write-Host "Command: ps aux | grep vm2_user_service" -ForegroundColor Gray
try {
    $result = ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 dheeraj2@MyVM2 "ps aux | grep 'vm2_user_service' | grep -v grep"
    if ($result) {
        Write-Host "Status: RUNNING" -ForegroundColor Green
        Write-Host "Process: $result" -ForegroundColor Green
    } else {
        Write-Host "Status: NOT RUNNING" -ForegroundColor Red
    }
} catch {
    Write-Host "ERROR: Cannot SSH to MyVM2" -ForegroundColor Red
    Write-Host "Details: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Check VM2 - Log file
Write-Host "Checking user_service.log:" -ForegroundColor Yellow
try {
    $log = ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 dheeraj2@MyVM2 "tail -10 user_service.log 2>/dev/null || echo 'Log file not found'"
    Write-Host $log -ForegroundColor White
} catch {
    Write-Host "ERROR: Cannot read log file" -ForegroundColor Red
}
Write-Host ""

# Check VM3 - Product Service
Write-Host "[CHECK 3] VM3 (MyVM3) - Product Service" -ForegroundColor Yellow
Write-Host "Command: ps aux | grep vm3_product_service" -ForegroundColor Gray
try {
    $result = ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 dheeraj3@MyVM3 "ps aux | grep 'vm3_product_service' | grep -v grep"
    if ($result) {
        Write-Host "Status: RUNNING" -ForegroundColor Green
        Write-Host "Process: $result" -ForegroundColor Green
    } else {
        Write-Host "Status: NOT RUNNING" -ForegroundColor Red
    }
} catch {
    Write-Host "ERROR: Cannot SSH to MyVM3" -ForegroundColor Red
    Write-Host "Details: $($_.Exception.Message)" -ForegroundColor Red
}
Write-Host ""

# Check VM3 - Log file
Write-Host "Checking product_service.log:" -ForegroundColor Yellow
try {
    $log = ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 dheeraj3@MyVM3 "tail -10 product_service.log 2>/dev/null || echo 'Log file not found'"
    Write-Host $log -ForegroundColor White
} catch {
    Write-Host "ERROR: Cannot read log file" -ForegroundColor Red
}
Write-Host ""

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Service Status Check Complete" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Summary:" -ForegroundColor Cyan
Write-Host "  If RUNNING appears above, services are active" -ForegroundColor White
Write-Host "  If NOT RUNNING appears, start services with startup script" -ForegroundColor White
Write-Host "  Check log files above for error messages" -ForegroundColor White
Write-Host ""
