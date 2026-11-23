#!/usr/bin/env bash
# compile-solidity-templates.sh — compile every Solidity template in the repo
# with solc and fail on any error.
#
# Used by CI (.github/workflows/build.yml, job `solc_templates`) and runnable
# locally by developers. This is the CI equivalent of the hand-run compile
# check that found 8 real template errors on 2026-11-23; regressions must be
# caught here, not by hand.
#
# Templates are extensionless files; each is copied to a temp dir with a
# `.sol` suffix before compiling (solc needs the suffix for import
# resolution under --base-path). All template imports are
# `@openzeppelin/...`, resolved via --include-path.
#
# Environment:
#   SOLC            solc binary to use (default: `solc` from PATH)
#   OZ_NODE_MODULES path to a node_modules dir containing
#                   @openzeppelin/contracts. If unset, tried in order:
#                   <repo-root>/node_modules,
#                   ~/cios/opt/openzeppelin/node_modules
#
# Usage:
#   tools/compile-solidity-templates.sh [extra .sol file or directory ...]
# Extra paths are compiled in addition to the template dirs, so generated
# contract outputs can be gated the same way.
set -u

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOLC="${SOLC:-solc}"
if ! command -v "$SOLC" >/dev/null 2>&1; then
  echo "error: solc not found (SOLC=$SOLC). Install solc 0.8.39 or set SOLC." >&2
  exit 2
fi

if [ -z "${OZ_NODE_MODULES:-}" ]; then
  for cand in "$REPO_ROOT/node_modules" "$HOME/cios/opt/openzeppelin/node_modules"; do
    if [ -d "$cand/@openzeppelin/contracts" ]; then
      OZ_NODE_MODULES="$cand"
      break
    fi
  done
fi
if [ -z "${OZ_NODE_MODULES:-}" ] || [ ! -d "$OZ_NODE_MODULES/@openzeppelin/contracts" ]; then
  echo "error: @openzeppelin/contracts not found. Set OZ_NODE_MODULES to a" >&2
  echo "node_modules dir containing it, e.g. after:" >&2
  echo "  npm install @openzeppelin/contracts@5.6.1" >&2
  exit 2
fi

WORK="$(mktemp -d)"
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

PASS=0
FAIL=0
FAILED_FILES=()

# compile_one <source-file> <label>: copy to $WORK (with .sol suffix) and compile.
compile_one() {
  local src="$1" label="$2"
  local dest log
  # Strip a trailing .sol (if any) so extensionless templates and real
  # .sol files both land as <label>.sol without a doubled suffix.
  dest="$WORK/${label%.sol}.sol"
  mkdir -p "$(dirname "$dest")"
  cp "$src" "$dest"
  log="$WORK/$label.log"
  if "$SOLC" --base-path "$WORK" --include-path "$OZ_NODE_MODULES" --bin "$dest" >"$log" 2>&1; then
    echo "OK   $label"
    PASS=$((PASS + 1))
  else
    echo "FAIL $label"
    sed 's/^/  /' "$log"
    FAIL=$((FAIL + 1))
    FAILED_FILES+=("$label")
  fi
}

# compile_dir <dir> <label-prefix>: compile every regular file in the dir.
compile_dir() {
  local dir="$1" prefix="$2"
  if [ ! -d "$dir" ]; then
    echo "error: template dir not found: $dir" >&2
    exit 2
  fi
  local f
  for f in "$dir"/*; do
    [ -f "$f" ] || continue
    compile_one "$f" "$prefix/$(basename "$f")"
  done
}

echo "solc: $($SOLC --version | head -1)"
echo "OpenZeppelin: $OZ_NODE_MODULES/@openzeppelin/contracts"

compile_dir "$REPO_ROOT/lang/skynet/web3/templates" "skynet"
compile_dir "$REPO_ROOT/contrib/ai-lang/templates" "ai-lang"

for extra in "$@"; do
  if [ -d "$extra" ]; then
    compile_dir "$extra" "extra/$(basename "$extra")"
  elif [ -f "$extra" ]; then
    compile_one "$extra" "extra/$(basename "$extra")"
  else
    echo "error: no such file or directory: $extra" >&2
    exit 2
  fi
done

echo "---"
echo "$PASS passed, $FAIL failed"
if [ "$FAIL" -gt 0 ]; then
  echo "failed: ${FAILED_FILES[*]}"
  exit 1
fi
