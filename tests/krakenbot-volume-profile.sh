#!/bin/sh
# Job #2716: paper krakenbot session volume profile indicator unit tests.
set -eu
cd "$(dirname "$0")/.."
python3 -m pytest -q -p no:cacheprovider krakenbot/tests/test_volume_profile.py >/dev/null
echo "krakenbot volume profile: ok"
