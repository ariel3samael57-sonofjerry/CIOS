#!/usr/bin/env python3
import sys
print('''table ip filter {
  chain gov_forward {
    ip saddr 10.8.0.10 udp dport 443 counter drop
    # other rules
  }
}''')
sys.exit(0)
