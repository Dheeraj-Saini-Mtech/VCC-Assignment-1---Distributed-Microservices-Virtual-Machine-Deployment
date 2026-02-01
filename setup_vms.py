#!/usr/bin/env python3
import paramiko
import time

vms = [('192.168.1.14', 'dheeraj1'), ('192.168.1.15', 'dheeraj2'), ('192.168.1.16', 'dheeraj3')]

for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    print(f"Setting up {ip}...")
    
    # Install pip3 using apt (with sudo)
    cmd1 = 'echo Cyclone@1 | sudo -S apt update && sudo apt install -y python3-pip 2>&1'
    stdin, stdout, stderr = ssh.exec_command(cmd1)
    exit_code = stdout.channel.recv_exit_status()
    print(f"  apt install exit code: {exit_code}")
    time.sleep(2)
    
    # Install Flask using pip3 (no sudo needed for user install)
    cmd2 = 'python3 -m pip install --user flask requests 2>&1'
    stdin, stdout, stderr = ssh.exec_command(cmd2)
    exit_code = stdout.channel.recv_exit_status()
    output = stdout.read().decode()
    print(f"  pip install exit code: {exit_code}")
    if 'Successfully installed' in output:
        print(f"  ✓ Packages installed successfully")
    
    ssh.close()
    time.sleep(2)

print('\nSetup complete')
