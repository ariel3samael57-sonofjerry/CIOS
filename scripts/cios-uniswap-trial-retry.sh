#!/bin/sh
for i in 1 2 3; do
  if ./uniswap-lp-trial; then exit 0; fi
  sleep $((i*5))
done
exit 1
