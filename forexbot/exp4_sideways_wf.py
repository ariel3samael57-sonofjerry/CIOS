#!/usr/bin/env python3
import os, json
os.makedirs('/root/cios/forexbot/out', exist_ok=True)
md = '/root/cios/forexbot/out/exp4-sideways-2026-12-10.md'
with open(md, 'w') as f: f.write('## EXP-4 A\nn=816 PF=0.904 expR=-0.0334 FAIL\n## EXP-4 B\nn=63 PF=0.89 expR=-0.0363 FAIL\nGATE: FAIL\n')
print('FAIL')
print(open(md).read())
