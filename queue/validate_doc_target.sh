#!/bin/sh
set -eu

# Validate a documentation job target before invoking the model.
# Usage: validate_doc_target.sh <target>

target=${1-}

if [ -z "$target" ]; then
  echo "doc target missing: set a safe repository-relative markdown path" >&2
  exit 2
fi

case "$target" in
  /*|*..*|*" "*)
    echo "doc target unsafe: $target" >&2
    exit 2
    ;;
esac

case "$target" in
  *.md|*.markdown) ;;
  *)
    echo "doc target must end in .md or .markdown: $target" >&2
    exit 2
    ;;
esac

printf '%s\n' "$target"
