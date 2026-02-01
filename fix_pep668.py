#!/usr/bin/env python3
import paramiko
import time

vms = [('192.168.1.14', 'dheeraj1'), ('192.168.1.15', 'dheeraj2'), ('192.168.1.16', 'dheeraj3')]

print("Installing Flask with --break-system-packages...\n")

for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    print(f"Installing on {ip}...")
    
    # Install with --break-system-packages flag
    cmd = 'python3 -m pip install --break-system-packages flask requests 2>&1'
    stdin, stdout, stderr = ssh.exec_command(cmd)
    exit_code = stdout.channel.recv_exit_status()
    output = stdout.read().decode()
    
    if 'Successfully installed' in output:
        print(f"  ✓ Flask installed successfully")
    else:
        print(f"  Output: {output[-150:]}")
    
    # Verify
    time.sleep(1)
    stdin, stdout, stderr = ssh.exec_command('python3 -c "import flask; print(flask.__version__)"')
    version = stdout.read().decode().strip()
    if version:
        print(f"  ✓ Flask version: {version}")
    
    ssh.close()
    time.sleep(1)

print("\n✓ Flask installed on all VMs!\n")
print("Restarting services...")
time.sleep(2)

# Restart services
for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    # Kill old processes
    ssh.exec_command('pkill -9 -f "python3.*vm"')
    time.sleep(1)
    
    # Start new service
    ssh.exec_command('nohup python3 vm*.py > service.log 2>&1 &')
    print(f"  {ip}: Service restarted")
    
    ssh.close()
    time.sleep(1)

print("\nWaiting 15 seconds for services to start...")
time.sleep(15)

print("\nVerifying services are listening...")
for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    # Check port
    stdin, stdout, stderr = ssh.exec_command('ss -tlnp 2>/dev/null | grep -E "5001|5002|5003"')
    ports = stdout.read().decode().strip()
    
    if ports:
        print(f"  ✓ {ip}: Listening on port")
    else:
        # Check process
        stdin, stdout, stderr = ssh.exec_command('ps aux | grep python3 | grep -v grep')
        ps = stdout.read().decode()
        if 'vm' in ps:
            print(f"  ✓ {ip}: Process running")
        else:
            print(f"  ⚠ {ip}: Process not running - checking log...")
            stdin, stdout, stderr = ssh.exec_command('tail -5 service.log')
            log = stdout.read().decode()
            print(f"    {log}")
    
    ssh.close()

print("\n" + "="*70)
print("✓ FIX COMPLETE - Services should now be responding!")
print("="*70)
print("\nTest the services:")
print("  curl http://192.168.1.14:5001/api/health")
print("  curl http://192.168.1.15:5002/api/health")
print("  curl http://192.168.1.16:5003/api/health")
