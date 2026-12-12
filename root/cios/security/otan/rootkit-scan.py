#!/usr/bin/env python3
import os, subprocess, sys, time
def scan():
    pids = set()
    for e in os.listdir('/proc'):
        if e.isdigit(): pids.add(int(e))
    out = subprocess.check_output(['ps','-eo','pid,comm,exe'], text=True).splitlines()
    ps_pids = set()
    for l in out[1:]:
        f = l.split()
        if f and f[0].isdigit(): ps_pids.add(int(f[0]))
    hidden = pids - ps_pids
    print('Hidden PIDs:', hidden)
    for pid in list(pids)[:5]:
        try:
            exe = os.readlink(f'/proc/{pid}/exe')
            if '(deleted)' in exe or not os.path.exists(exe):
                print('Deleted exe:', pid, exe)
        except: pass
    if os.path.exists('/etc/ld.so.preload'):
        print('ld.so.preload present')
if __name__ == '__main__':
    scan()
