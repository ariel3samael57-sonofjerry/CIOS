#!/usr/bin/env bash
# Ed25519 update packages: a good signature is accepted, a change past the
# old 2 KB window is rejected, and a short or foreign trailer is rejected.
set -euo pipefail

root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$root"

# Per-run temp dir for ALL artifacts (binaries included). Fixed /tmp
# paths raced when host gates ran in parallel across worker lanes:
# one gate overwrote a test binary while another executed it, flaking
# this test (2026-12-01, job #916 ingest).
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

cc -O2 -Wall -Ithird_party/monocypher -Ikernel/include \
    -o "$tmp/cios-keygen-test" \
    tools/cios-keygen.c \
    third_party/monocypher/monocypher.c \
    third_party/monocypher/monocypher-ed25519.c
cc -O2 -Wall -Ithird_party/monocypher -Ikernel/include \
    -o "$tmp/mkupdate-test" \
    tools/mkupdate.c \
    third_party/monocypher/monocypher.c \
    third_party/monocypher/monocypher-ed25519.c
cc -O2 -Wall -Ithird_party/monocypher -Ikernel/include \
    -o "$tmp/verify-update-test" \
    tools/verify-update.c kernel/update_sig.c \
    third_party/monocypher/monocypher.c \
    third_party/monocypher/monocypher-ed25519.c

"$tmp/cios-keygen-test" "$tmp/a.key" "$tmp/a.pub"
"$tmp/cios-keygen-test" "$tmp/b.key" "$tmp/b.pub"
python3 - "$tmp/payload" <<'PY'
import sys
open(sys.argv[1], "wb").write(bytes([i % 251 for i in range(3000)]))
PY

CIOS_UPDATE_KEY="$tmp/a.key" "$tmp/mkupdate-test" "$tmp/ok.pkg" 0.99.0 "$tmp/payload"
"$tmp/verify-update-test" "$tmp/ok.pkg" "$tmp/a.pub"

python3 - "$tmp" <<'PY'
import sys
tmp = sys.argv[1]
pkg = open(tmp + "/ok.pkg", "rb").read()
# 44-byte AIUP header, 3000-byte payload, 72-byte Ed25519 trailer.
if len(pkg) != 44 + 3000 + 72:
    raise SystemExit(f"unexpected package length {len(pkg)}")
bad = bytearray(pkg)
bad[44 + 2500] ^= 0x01
open(tmp + "/tail.pkg", "wb").write(bad)
bad2 = bytearray(pkg)
bad2[44] ^= 0x01
open(tmp + "/head.pkg", "wb").write(bad2)
open(tmp + "/short.pkg", "wb").write(pkg[:-72])
open(tmp + "/old.pkg", "wb").write(pkg[:-72] + b"\x00\x01\x02\x03")
PY

fail() {
    if "$1" "$2" "$3" >"$tmp/sig-case.err" 2>&1; then
        echo "update-sig: $2 was accepted and should have been rejected" >&2
        exit 1
    fi
}
fail "$tmp/verify-update-test" "$tmp/tail.pkg" "$tmp/a.pub"
fail "$tmp/verify-update-test" "$tmp/head.pkg" "$tmp/a.pub"
fail "$tmp/verify-update-test" "$tmp/short.pkg" "$tmp/a.pub"
fail "$tmp/verify-update-test" "$tmp/old.pkg" "$tmp/a.pub"
fail "$tmp/verify-update-test" "$tmp/ok.pkg" "$tmp/b.pub"

if [ -f build/x86_64/aios-kernel.elf ] && [ -f build/keys/update.pub ]; then
    python3 - <<'PY'
import pathlib
pub = pathlib.Path("build/keys/update.pub").read_bytes()
elf = pathlib.Path("build/x86_64/aios-kernel.elf").read_bytes()
if len(pub) != 32 or pub not in elf:
    raise SystemExit("baked public key is missing from aios-kernel.elf")
print("update-sig: kernel image contains the build public key")
PY
fi

echo "update-sig: ok"
