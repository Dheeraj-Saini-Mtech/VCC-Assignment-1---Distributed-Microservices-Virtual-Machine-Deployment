#!/usr/bin/env python3
import paramiko
import time

vms = [('192.168.1.14', 'dheeraj1'), ('192.168.1.15', 'dheeraj2'), ('192.168.1.16', 'dheeraj3')]

print("Installing Flask & Requests on all VMs...\n")

for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    print(f"Installing on {ip}...")
    
    # Install using python3 -m pip install --user
    cmd = 'python3 -m pip install --user flask requests --quiet 2>&1'
    stdin, stdout, stderr = ssh.exec_command(cmd)
    exit_code = stdout.channel.recv_exit_status()
    output = stdout.read().decode()
    
    if exit_code == 0:
        print(f"  ✓ Installation successful")
    else:
        # Try without --quiet to see error
        cmd2 = 'python3 -m pip install --user flask requests 2>&1'
        stdin, stdout, stderr = ssh.exec_command(cmd2)
        exit_code = stdout.channel.recv_exit_status()
        output = stdout.read().decode()
        print(f"  Exit code: {exit_code}")
        if 'Successfully installed' in output:
            print(f"  ✓ Installed successfully")
        else:
            print(f"  Note: {output[-100:]}")
    
    # Verify installation
    time.sleep(1)
    stdin, stdout, stderr = ssh.exec_command('python3 -c "import flask; print(flask.__version__)"')
    version = stdout.read().decode().strip()
    if version:
        print(f"  ✓ Flask version: {version}")
    else:
        print(f"  ⚠ Could not verify installation")
    
    ssh.close()
    time.sleep(1)

print("\n✓ Flask installation complete on all VMs!")
print("\nNow restarting services...")
time.sleep(2)

# Restart services
for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    # Kill old processes
    ssh.exec_command('pkill -f "python3.*vm"')
    time.sleep(1)
    
    # Start new service
    ssh.exec_command('nohup python3 vm*.py > service.log 2>&1 &')
    print(f"  {ip}: Service started")
    
    ssh.close()
    time.sleep(1)

print("\n✓ All services restarted!")
print("Waiting 10 seconds for services to stabilize...")
time.sleep(10)

# Verify services are running
print("\nVerifying services...")
for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    # Check if port is listening
    stdin, stdout, stderr = ssh.exec_command('ss -tlnp 2>/dev/null | grep -E "5001|5002|5003" || netstat -tlnp 2>/dev/null | grep -E "5001|5002|5003"')
    ports = stdout.read().decode().strip()
    
    if ports:
        print(f"  ✓ {ip}: Service listening")
    else:
        print(f"  ⚠ {ip}: Checking status...")
        stdin, stdout, stderr = ssh.exec_command('ps aux | grep python3 | grep vm')
        ps = stdout.read().decode().strip()
        if ps:
            print(f"    Process running but not listening yet")
        else:
            stdin, stdout, stderr = ssh.exec_command('tail -10 service.log')
            log = stdout.read().decode()
            print(f"    Error in log: {log[-100:]}")
    
    ssh.close()

print("\n" + "="*60)
print("Setup complete! Services should now be accessible:")
print("="*60)
print("  Orchestrator: http://192.168.1.14:5001/api/health")
print("  User Service: http://192.168.1.15:5002/api/health")
print("  Product Service: http://192.168.1.16:5003/api/health")
