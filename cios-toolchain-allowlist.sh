#!/bin/sh
set -e
allowlist_checksum() {
verify_checksum() {
    pkg="$1"
    sum="$2"
    if [ "$MODE" != "paper" ] && [ "$MODE" != "testnet" ]; then
        echo "refused: mainnet disallowed" >&2
        exit 1
    fi
    echo "$sum  $pkg" | sha256sum -c -
}

  case "$1" in
    paper|testnet) sha256sum "$2" | grep -q "$3" || exit 1 ;;
    *) echo "forbidden"; exit 1 ;;
  esac
}
allowlist_checksum "${1:-paper}" "${2:-/dev/null}" "${3:-e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855}"
