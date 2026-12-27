#!/bin/sh
set -eu

HOSTNAME=$(hostname)

if [ ! -e /dev/kvm ]; then
    echo "host=$HOSTNAME kvm=absent"
    exit 0
fi

CPUINFO=$(grep -m1 "model name" /proc/cpuinfo | cut -d: -f2 | xargs)
VMX=$(grep -c " vmx " /proc/cpuinfo || true)
SVM=$(grep -c " svm " /proc/cpuinfo || true)

if [ "$VMX" -gt 0 ]; then
    echo "host=$HOSTNAME kvm=present cpu=$CPUINFO flag=vmx"
elif [ "$SVM" -gt 0 ]; then
    echo "host=$HOSTNAME kvm=present cpu=$CPUINFO flag=svm"
else
    echo "host=$HOSTNAME kvm=present cpu=$CPUINFO flag=none"
fi
