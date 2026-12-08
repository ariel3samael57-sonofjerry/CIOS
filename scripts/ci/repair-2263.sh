#!/bin/sh
set -e
git fetch origin main
git checkout -b ec2/q-2508-rebased origin/main
git cherry-pick --allow-empty $(git log --oneline origin/ec2/q-2508-implement-gui-terminal-slice-b-keyboard- --not origin/main | tail -1 | cut -d' ' -f1)
echo "rebased+de-grafted; verify CI green before merge wave"
