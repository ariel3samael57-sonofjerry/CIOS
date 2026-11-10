#!/bin/bash
# why-slow.sh

echo "=== Load Average (1, 5, 15 min) ==="
cat /proc/loadavg

echo ""
echo "=== Memory ==="
free -h

echo ""
echo "=== Disk I/O (Top 5 processes by IO) ==="
if command -v iotop &> /dev/null; then
    sudo iotop -b -n 1 -o | head -n 10
else
    echo "iotop not installed. Running vmstat snapshot:"
    vmstat 1 3
fi

echo ""
echo "=== Top 5 CPU Processes ==="
ps -eo pid,cmd,%cpu --sort=-%cpu | head -n 6
