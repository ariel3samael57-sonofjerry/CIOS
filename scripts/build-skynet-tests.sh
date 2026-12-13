#!/bin/sh
set -e
echo "building skynet bytecode tests"
cc -std=c11 -ffreestanding -nostdlib -o skynet-test skynet-test.c
echo "bytecode tests built"
