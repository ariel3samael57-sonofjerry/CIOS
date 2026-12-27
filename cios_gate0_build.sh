#!/bin/sh
set -eu

echo "CIOS Gate 0: native build diagnostic"

make clean
make ARCH=x86_64

echo "Artifact:"
ls -l cios

echo "SHA256:"
sha256sum cios
