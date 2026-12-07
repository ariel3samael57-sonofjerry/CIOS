#!/usr/bin/env python3

import json
import os

def next_install_batch_name():
    counter_file = '/root/cios/state/colab-batch-counter.json'

    if not os.path.exists(counter_file):
        max_rotation_state = 0
        existing_zips = []
    else:
        with open(counter_file, 'r') as f:
            data = json.load(f)
            max_rotation_state = data.get('max_rotation_state', 0)
            existing_zips = data.get('existing_zips', [])

    next_batch = max(max_rotation_state, len(existing_zips)) + 1

    with open(counter_file, 'w') as f:
        json.dump({'max_rotation_state': next_batch, 'existing_zips': existing_zips}, f)

    return next_batch

# Example usage
print(next_install_batch_name())
