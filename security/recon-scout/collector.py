import json

def read_time_core_state():
    """Reads the Time Core state from timecore.json."""
    try:
        with open('/root/cios/state/timecore.json', 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return None

def map_verdict_to_level(verdict):
    """Maps the Time Core verdict to a level."""
    if verdict == 'nominal':
        return 'quiet'
    elif verdict in ['drift', 'peer-skew', 'unsynchronized']:
        return 'watch'
    elif verdict in ['offset-alert', 'source-disagreement']:
        return 'contact'
    elif verdict in ['step', 'tamper-signal']:
        return 'engaged'
    else:
        return 'unknown'

def collect_time_sector_data():
    """Collects data from the Time Core for the TIME sector."""
    time_core_state = read_time_core_state()
    if time_core_state is None:
        return {
            'readiness': 'unknown',
            'levels': {'quiet': 0, 'watch': 0, 'contact': 0, 'engaged': 0},
            'findings': [],
            'overall_readiness': 'unknown'
        }

    readiness = time_core_state.get('readiness', 'unknown')
    levels = {level: 0 for level in ['quiet', 'watch', 'contact', 'engaged']}
    findings = []

    for entry in time_core_state.get('entries', []):
        level = map_verdict_to_level(entry['verdict'])
        levels[level] += 1
        findings.append(f"Verdict: {entry['verdict']}, Offset: {entry['offset']}")

    overall_readiness = min(levels.keys(), key=lambda k: levels[k], default='unknown')

    return {
        'readiness': readiness,
        'levels': levels,
        'findings': findings,
        'overall_readiness': overall_readiness
    }
