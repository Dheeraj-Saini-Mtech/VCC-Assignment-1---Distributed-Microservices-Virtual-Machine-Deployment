# Start VirtualBox VMs and start microservice processes via SSH
# Usage: run in PowerShell as Administrator from your workstation
# It will start the VMs headless, wait for SSH, then start the Python services (prompts for SSH passwords)

$vmList = @(
    @{Name='MyVM01'; User='dheeraj1'; ServiceCmd='cd ~/ && export VM2_URL="http://MyVM2:5002"; export VM3_URL="http://MyVM3:5003"; nohup python3 vm1_orchestrator.py > orchestrator.log 2>&1 "&"'},
    @{Name='MyVM2';  User='dheeraj2'; ServiceCmd='cd ~/ && nohup python3 vm2_user_service.py > user_service.log 2>&1 "&"'},
    @{Name='MyVM3';  User='dheeraj3'; ServiceCmd='cd ~/ && nohup python3 vm3_product_service.py > product_service.log 2>&1 "&"'}
)

# Path to VBoxManage (default)
$vbxpath = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
if (-not (Test-Path $vbxpath)) { $vbxpath = "VBoxManage" }

Write-Host "Starting VirtualBox VMs and services..." -ForegroundColor Cyan

foreach ($vm in $vmList) {
    $name = $vm.Name
    Write-Host "Starting VM: $name" -ForegroundColor Yellow
    & $vbxpath startvm $name --type headless | Out-Null
}

# Wait for SSH on each VM
function Wait-ForSsh($host, $timeoutSec=120) {
    $start = Get-Date
    while ((Get-Date) - $start -lt (New-TimeSpan -Seconds $timeoutSec)) {
        $res = Test-NetConnection -ComputerName $host -Port 22 -WarningAction SilentlyContinue
        if ($res.TcpTestSucceeded) { return $true }
        Start-Sleep -Seconds 3
    }
    return $false
}

foreach ($vm in $vmList) {
    $name = $vm.Name
    Write-Host "Waiting for SSH on $name..." -ForegroundColor Gray
    $ok = Wait-ForSsh -host $name -timeoutSec 120
    if (-not $ok) {
        Write-Host "WARNING: SSH did not become available on $name within timeout." -ForegroundColor Red
    } else {
        Write-Host "SSH reachable on $name" -ForegroundColor Green
    }
}

# Open firewall (ufw) and start services via SSH (will prompt for password *********)
foreach ($vm in $vmList) {
    $name = $vm.Name
    $user = $vm.User
    $cmd = $vm.ServiceCmd
    Write-Host "Configuring firewall and starting service on $name as $user..." -ForegroundColor Yellow

    # Determine port based on VM
    switch ($name) {
        'MyVM01' { $port = 5001 }
        'MyVM2'  { $port = 5002 }
        'MyVM3'  { $port = 5003 }
        default  { $port = $null }
    }

    if ($port) {
        $fwCmd = "echo ********* | sudo -S ufw allow $port/tcp; echo ********* | sudo -S ufw reload"
        try {
            ssh -o StrictHostKeyChecking=no $user@$name $fwCmd
            Write-Host "Opened port $port on $name (ufw)" -ForegroundColor Green
        } catch {
            Write-Host "WARNING: Could not configure ufw on $name: $($_.Exception.Message)" -ForegroundColor Yellow
        }
    }

    # Start the service
    try {
        ssh -o StrictHostKeyChecking=no $user@$name $cmd
        Write-Host "Start command sent to $name" -ForegroundColor Green
    } catch {
        Write-Host "ERROR: Failed to run SSH command on $name: $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host "All start commands issued. Give services a few seconds to initialize." -ForegroundColor Cyan
Write-Host "You can verify with: Test-NetConnection -ComputerName MyVM01 -Port 5001 -InformationLevel Detailed" -ForegroundColor White
Write-Host "Or run: Invoke-WebRequest -Uri 'http://MyVM01:5001/api/health' -UseBasicParsing" -ForegroundColor White
