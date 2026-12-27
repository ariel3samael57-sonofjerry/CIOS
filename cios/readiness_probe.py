import json
import os
import sys

def probe():
    stages = {}
    for f in os.listdir('.'):
        if f.startswith('stage_') and f.endswith('.json'):
            try:
                with open(f) as fh:
                    data = json.load(fh)
                    stages[f] = data.get('kept', 0)
            except Exception:
                pass
    
    timeouts = 0
    if os.path.exists('fx2_size.log'):
        with open('fx2_size.log') as fh:
            for line in fh:
                if 'timeout' in line.lower():
                    timeouts += 1

    hf_present = os.path.exists('hf_manifest.json')

    blocking = []
    if not stages:
        blocking.append("no stage data")
    if timeouts > 0:
        blocking.append(f"{timeouts} timeouts")
    if not hf_present:
        blocking.append("hf manifest missing")

    ready = len(blocking) == 0

    report = {
        "stages": stages,
        "timeouts": timeouts,
        "hf_manifest": hf_present,
        "ready": ready,
        "blocking": blocking
    }

    print(json.dumps(report, indent=2))
    return 0 if ready else 1

if __name__ == "__main__":
    sys.exit(probe())
