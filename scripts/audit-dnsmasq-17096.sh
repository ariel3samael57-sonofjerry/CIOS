#!/bin/sh
set -e
for h in ec2 contabo; do
  echo "== $h =="
  ssh "$h" 'dnsmasq --version; apt-cache changelog dnsmasq | head -20'
  for d in pa.gov ssa.gov usps.com scscourt.org amber.pa.gov; do
    dig +short A "$d" @"$h" | grep -E '0\.0\.0\.0|::' || true
    dig +short AAAA "$d" @"$h" | grep -E '0\.0\.0\.0|::' || true
  done
done
