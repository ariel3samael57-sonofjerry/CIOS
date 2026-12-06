#!/bin/sh
set -e
. "$(dirname "$0")/slice-a-harness.sh"
for app in Terminal Files Editor Settings; do
  open_app "$app"
  assert_render "$app"
done
if boot_gui_disabled; then
  assert_reaches_shell
fi
echo "VERDICT: PASS slice-B gui-v1-verify"
