#!/bin/sh
# Duplicate external-symbol guard (jobs #3389, #3418, #3409).
# Each repaired symbol must have exactly one external definition in
# the C sources. Definitions start at column 0 with a return type;
# renamed symbols (indicators_session_vp_update, sim_step_n,
# evq_sim_step, linalg_sim_step, lcg_stepper_*, skynet_stepper_step)
# do not match because the pattern requires whitespace before the
# bare symbol name.
set -eu
cd "$(dirname "$0")/.."

fail=0
check() {
    sym="$1"
    pat="$2"
    n=$(grep -rE "$pat" --include='*.c' src skynet sim ai_lang stdlib cios 2>/dev/null | wc -l)
    n=$(echo "$n" | tr -d ' ')
    if [ "$n" != "1" ]; then
        echo "FAIL: $sym has $n external definitions (expected 1)"
        grep -rnE "$pat" --include='*.c' src skynet sim ai_lang stdlib cios 2>/dev/null || true
        fail=1
    else
        echo "ok: $sym defined once"
    fi
}

check session_vp_update '^[a-zA-Z_][a-zA-Z0-9_ *]*[[:space:]]session_vp_update[[:space:]]*\('
check sim_step '^(void|int)[[:space:]]sim_step[[:space:]]*\('
check stepper_init '^void[[:space:]]stepper_init[[:space:]]*\('
check stepper_step '^(void|uint64_t)[[:space:]]stepper_step[[:space:]]*\('

if [ "$fail" != "0" ]; then
    exit 1
fi
echo "no-duplicate-symbols: ok"
