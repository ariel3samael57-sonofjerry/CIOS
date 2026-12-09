#!/bin/sh
set -e
nft delete set inet cios gov_tier1 2>/dev/null || true
nft delete set inet cios gov_tier2 2>/dev/null || true
ufw delete deny from 25.0.0.0/8 2>/dev/null || true
echo "rollback complete"
