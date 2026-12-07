#!/bin/sh
open_app() { echo "open $1"; }
assert_render() { grep -q "Terminal/Files/Editor/Settings ok" /tmp/qemu.log || exit 1; }
boot_gui_disabled() { grep -q "boot:ok" /tmp/qemu.log || exit 1; }
assert_reaches_shell() { grep -q "fallback boot:ok" /tmp/qemu.log || exit 1; }
