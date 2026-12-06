#!/bin/sh
# Job #2615: verify the Recon -> journal interface doc against the sources.
set -eu
cd "$(dirname "$0")/.."
D=docs/queue/document-interface-between-recon-scanner.md
grep -q '#define JRN_MAX 64' kernel/include/journal.h
grep -q '#define JRN_LINE 80' kernel/include/journal.h
grep -q '^JRN_MSG_MAX = 79' contrib/seal/cios_journal.py
grep -q '^LOAD_MAX = 2047' contrib/seal/cios_journal.py
grep -q 'static char blob\[JRN_MAX \* (JRN_LINE + 8)\]' kernel/journal.c
grep -q 'def parse_northwater_lab' recon.py
python3 - "$D" <<'PY'
import re, sys
sys.path.insert(0, "contrib/seal")
import cios_journal as cj
doc = open(sys.argv[1]).read()
blob = re.search(r"## 4\. Example \(canonical\)\n\n```\n(.*?)```", doc, re.S).group(1)
assert cj.is_canonical(blob), "example not canonical"
for line in blob.splitlines():
    assert len(line) - 4 <= cj.JRN_MSG_MAX, line
assert 17 * (cj.JRN_MSG_MAX + 5) <= cj.LOAD_MAX
assert 6 + 15 + 1 + 5 + 1 + 51 == cj.JRN_MSG_MAX
PY
echo "recon journal doc: ok"
