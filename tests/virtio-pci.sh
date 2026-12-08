#!/bin/sh
# Host-side modern virtio-pci capability and negotiation checks.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p build
cc -std=c11 -Wall -Wextra -Werror -Ikernel/include \
    -o build/virtio-pci-test tests/virtio-pci.c kernel/virtio_pci.c
./build/virtio-pci-test
