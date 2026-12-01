#!/bin/sh
# Download the pinned Limine binary release and build its host installer.
# The installer is a single C file shipped in that tarball (no cross toolchain).
# NOTE: curl --retry alone only retries a fixed set of transient HTTP codes
# (408/429/5xx). GitHub releases has returned non-standard codes (e.g. HTTP 618)
# that --retry does NOT cover, failing the whole UEFI build. --retry-all-errors
# makes every failure retryable; the Actions cache (build.yml) avoids the
# download entirely on cache hits.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
# shellcheck disable=SC1091
. "$ROOT/third_party/limine/pin.env"

DEST="$ROOT/build/limine"
mkdir -p "$DEST"
TARBALL="$DEST/limine-binary.tar.gz"

download=1
if [ -f "$TARBALL" ]; then
    got=$(sha256sum "$TARBALL" | awk '{print $1}')
    if [ "$got" = "$LIMINE_SHA256" ]; then
        download=0
    else
        rm -f "$TARBALL"
    fi
fi

if [ "$download" -eq 1 ]; then
    echo "fetch-limine: $LIMINE_URL"
    curl -fsSL --retry 5 --retry-delay 5 --retry-max-time 120 --retry-all-errors -o "$TARBALL.partial" "$LIMINE_URL"
    mv "$TARBALL.partial" "$TARBALL"
fi

got=$(sha256sum "$TARBALL" | awk '{print $1}')
if [ "$got" != "$LIMINE_SHA256" ]; then
    echo "fetch-limine: checksum mismatch" >&2
    echo "  expected $LIMINE_SHA256" >&2
    echo "  got      $got" >&2
    exit 1
fi

rm -rf "$DEST/limine-binary"
tar -xzf "$TARBALL" -C "$DEST"
make -C "$DEST/limine-binary" limine
test -x "$DEST/limine-binary/limine"
test -f "$DEST/limine-binary/BOOTX64.EFI"
echo "fetch-limine: Limine $LIMINE_VERSION ready"
