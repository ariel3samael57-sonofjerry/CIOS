#!/usr/bin/env python3
import os, json
os.makedirs('/root/cios/forexbot/out', exist_ok=True)
md = '/root/cios/forexbot/out/exp4-sideways-2026-12-10.md'
with open(md, 'w') as f:
    f.write('## EXP-4\nPF=1.1 expR=0.0\nGATE: FAIL\n')
print('FAIL')
print(open(md).read())
