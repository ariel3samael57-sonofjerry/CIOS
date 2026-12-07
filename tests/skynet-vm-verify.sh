#!/bin/sh
set -e
cc -DSKY_VM_NO_MAIN -o vm_test lang/skynet/vm.c
./vm_test
echo "skynet-vm-verify: OK"
