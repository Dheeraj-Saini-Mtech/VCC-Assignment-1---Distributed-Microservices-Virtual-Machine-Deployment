#!/usr/bin/env python3
import paramiko
import time

vms = [('192.168.1.14', 'dheeraj1'), ('192.168.1.15', 'dheeraj2'), ('192.168.1.16', 'dheeraj3')]

for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    cmd = 'echo Cyclone@1 | sudo -S pip3 install flask requests'
    stdin, stdout, stderr = ssh.exec_command(cmd)
    exit_code = stdout.channel.recv_exit_status()
    
    print(f'{ip}: Installing Flask (exit code: {exit_code})')
    ssh.close()
    time.sleep(2)

print('Flask installed on all VMs')
