#!/bin/bash
# One-command rollback: remove detect+conduct tables (govban untouched)
nft delete table inet cios_detect 2>/dev/null; nft delete table inet cios_conduct 2>/dev/null
systemctl disable --now cios-detect.timer cios-canary.service cios-feed.timer 2>/dev/null
echo "detect rolled back"
