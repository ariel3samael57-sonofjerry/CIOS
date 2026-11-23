#!/bin/sh
# Host test for ip_checksum (kernel/ipv4.c). The function body is extracted
# from the kernel source at test time, so the test always checks the real code.
# Vectors: tests/ip-checksum.vectors (proposed by the CIOS dev queue's model,
# kept only where they matched both the kernel and an RFC 1071 reference).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p build
python3 - kernel/ipv4.c tests/ip-checksum.vectors build/ip-checksum-test.c <<'PY'
import re, sys
src = open(sys.argv[1]).read()
m = re.search(r"^uint16_t ip_checksum\(const void \*data, uint32_t len\) \{", src, re.M)
assert m, "ip_checksum not found in kernel/ipv4.c"
i = src.index("{", m.start()); d = 0
for j in range(i, len(src)):
    d += src[j] == "{"; d -= src[j] == "}"
    if d == 0: break
fn = src[m.start():j + 1]
cases = []
for ln in open(sys.argv[2]):
    ln = ln.split("#")[0].strip()
    if not ln: continue
    hx, exp = [x.strip() for x in ln.split("=>")]
    data = ", ".join("0x" + hx[k:k + 2] for k in range(0, len(hx), 2)) or "0"
    cases.append((data, len(hx) // 2, exp, hx))
out = ["#include <stdint.h>", "#include <stdio.h>", fn, "int main(void) {", "  int bad = 0;"]
for n, (data, ln, exp, hx) in enumerate(cases):
    out.append(f"  {{ static const uint8_t v[] = {{ {data} }}; uint16_t g = ip_checksum(v, {ln}u);")
    out.append(f"    if (g != {exp}) {{ printf(\"FAIL {hx}: got 0x%04x want {exp}\\n\", g); bad = 1; }} }}")
out += [f'  if (!bad) printf("ip-checksum: ok ({len(cases)} vectors)\\n");', "  return bad;", "}"]
open(sys.argv[3], "w").write("\n".join(out) + "\n")
PY
cc -std=c11 -Wall -Wextra -Werror -o build/ip-checksum-test build/ip-checksum-test.c
./build/ip-checksum-test
