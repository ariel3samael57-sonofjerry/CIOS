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

# Signed repository index (M9 #211): an index verifies, a tampered
# digest does not. The index is an AIUP package whose payload is the
# RIDX entry list, so the existing verifier checks it.
printf 'hello index' > "$tmp/f1.txt"
printf 'second file contents' > "$tmp/f2.bin"
CIOS_UPDATE_KEY="$tmp/a.key" /tmp/mkupdate-test --index "$tmp/repo.idx" 0.99.0 "$tmp/f1.txt" "$tmp/f2.bin"
/tmp/verify-update-test "$tmp/repo.idx" "$tmp/a.pub"
python3 - "$tmp" <<'PY'
import hashlib, struct, sys
tmp = sys.argv[1]
pkg = open(tmp + "/repo.idx", "rb").read()
assert pkg[:4] == b"AIUP"
body = pkg[44:-72]
assert body[:4] == b"RIDX", "index payload must start with RIDX"
count = struct.unpack("<I", body[4:8])[0]
assert count == 2, count
off = 8
for name in [tmp + "/f1.txt", tmp + "/f2.bin"]:
    nl = struct.unpack("<H", body[off:off+2])[0]; off += 2
    assert body[off:off+nl].decode() == name; off += nl
    size = struct.unpack("<I", body[off:off+4])[0]; off += 4
    dg = body[off:off+32]; off += 32
    data = open(name, "rb").read()
    assert size == len(data)
    assert dg == hashlib.blake2b(data, digest_size=32).digest()
bad = bytearray(pkg)
bad[44 + 8 + 2 + len(tmp + "/f1.txt") + 4] ^= 0x01
open(tmp + "/bad.idx", "wb").write(bad)
print("update-sig: index layout + digests ok")
PY
fail /tmp/verify-update-test "$tmp/bad.idx" "$tmp/a.pub"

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
