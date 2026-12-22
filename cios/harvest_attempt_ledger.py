# Attempt Ledger for Mellum Suite2 Tasks

import json
from datetime import datetime

def load_attempt_ledger(teacher, suite):
    try:
        with open(f"attempt_ledger_{teacher}_{suite}.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_attempt_ledger(teacher, suite, ledger):
    with open(f"attempt_ledger_{teacher}_{suite}.json", "w") as f:
        json.dump(ledger, f, indent=4)

def should_skip_task(teacher, suite, task):
    ledger = load_attempt_ledger(teacher, suite)
    if task in ledger and ledger[task]["kept"] == False:
        return True
    return False

def record_attempt(teacher, suite, task, attempted, kept):
    ledger = load_attempt_ledger(teacher, suite)
    ledger[task] = {
        "attempted": attempted,
        "kept": kept,
        "ts": datetime.now().isoformat()
    }
    save_attempt_ledger(teacher, suite, ledger)
