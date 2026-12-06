#!/usr/bin/env python3
import json, time, re
STATE="/root/cios/state/queue-flow-watch.json"
def check(log_lines, paused=False):
    now=time.time(); win=1800
    setups=[l for l in log_lines if re.search(r'(clone|worktree).*fail',l)]
    fails=[l for l in log_lines if 'failed-state' in l]
    alert = (len(setups)>=3) or (len(fails)>=5) or (not paused and False)
    return {"alert":alert,"trigger":"setup" if len(setups)>=3 else "delta","counts":len(setups),"window":win}
