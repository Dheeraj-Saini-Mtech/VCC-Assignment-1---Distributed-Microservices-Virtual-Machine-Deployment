#!/usr/bin/env python3
import paramiko
import time

vms = [('192.168.1.14', 'dheeraj1'), ('192.168.1.15', 'dheeraj2'), ('192.168.1.16', 'dheeraj3')]

for ip, user in vms:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(ip, username=user, password='Cyclone@1')
    
    # Kill old processes
    ssh.exec_command('pkill -f vm.*py')
    time.sleep(1)
    
    # Start service
    ssh.exec_command('nohup python3 vm*.py > service.log 2>&1 &')
    print(f'{ip}: Service restarted')
    ssh.close()
    time.sleep(1)

time.sleep(10)
print('Services should be running now')
