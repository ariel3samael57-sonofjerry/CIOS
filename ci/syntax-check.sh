#!/bin/sh
set -e
for f in $(find . -name '*.c' -o -name '*.h'); do
  gcc -fsyntax-only -std=c11 -Wall "$f" || exit 1
done
echo "syntax ok"
exit 0
