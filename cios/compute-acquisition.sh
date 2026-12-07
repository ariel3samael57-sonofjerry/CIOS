#!/bin/bash
# spot-market price watcher for compute-acquisition
set -euo pipefail
price=$(curl -s https://api.example.com/spot | jq -r .price)
echo "current spot: $price"
if [ "$price" -lt 100 ]; then
  echo "acquire"
fi
