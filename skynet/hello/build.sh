#!/bin/sh
set -e
echo "skynet hello-world build"
cc -std=c11 -o hello hello.c
./hello
echo "build ok"
