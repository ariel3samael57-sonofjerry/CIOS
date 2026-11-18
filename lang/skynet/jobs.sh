#!/usr/bin/env bash
set -euo pipefail

# CIOS Skynet Helper: Compile and test Skynet, SEAL, AI lang, and Reptilian.
# Reports missing tools using cios-toolchain inventory.
# Paper/testnet only. No secrets.

CIOS_ROOT="${CIOS_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
TOOLCHAIN_FILE="${CIOS_ROOT}/cios-toolchain"

log() {
    echo "[skynet-helper] $*"
}

check_tool() {
    local tool="$1"
    local required="${2:-false}"
    
    if command -v "$tool" &> /dev/null; then
        log "Found: $tool"
        return 0
    else
        log "Missing: $tool"
        if [[ "$required" == "true" ]]; then
            log "ERROR: Required tool '$tool' is missing."
            return 1
        fi
        return 1
    fi
}

report_missing_tools() {
    local missing=()
    
    # Check required tools
    for tool in gcc make git; do
        if ! command -v "$tool" &> /dev/null; then
            missing+=("$tool")
        fi
    done

    if [[ ${#missing[@]} -gt 0 ]]; then
        log "Missing required tools: ${missing[*]}"
        if [[ -f "$TOOLCHAIN_FILE" ]]; then
            log "Consulting cios-toolchain inventory..."
            for tool in "${missing[@]}"; do
                if grep -q "^${tool}:" "$TOOLCHAIN_FILE"; then
                    log "  $tool: $(grep "^${tool}:" "$TOOLCHAIN_FILE" | cut -d: -f2-)"
                else
                    log "  $tool: Not in inventory"
                fi
            done
        else
            log "cios-toolchain file not found at $TOOLCHAIN_FILE"
        fi
        return 1
    fi
    return 0
}

run_build() {
    local component="$1"
    local dir="$2"
    local cmd="$3"
    
    log "Building $component..."
    if [[ -d "$dir" ]]; then
        (cd "$dir" && eval "$cmd") || {
            log "ERROR: Build failed for $component"
            return 1
        }
    else
        log "WARNING: Directory $dir not found, skipping $component"
        return 0
    fi
}

run_test() {
    local component="$1"
    local dir="$2"
    local cmd="$3"
    
    log "Testing $component..."
    if [[ -d "$dir" ]]; then
        (cd "$dir" && eval "$cmd") || {
            log "ERROR: Test failed for $component"
            return 1
        }
    else
        log "WARNING: Directory $dir not found, skipping $component"
        return 0
    fi
}

main() {
    log "Starting Skynet helper pipeline"
    
    # Check required tools
    if ! report_missing_tools; then
        log "Pipeline aborted due to missing tools"
        exit 1
    fi

    # Define components and their build/test commands
    declare -A BUILD_CMDS=(
        ["skynet"]="make -C $CIOS_ROOT/lang/skynet"
        ["seal"]="make -C $CIOS_ROOT/lang/seal"
        ["ai-lang"]="make -C $CIOS_ROOT/lang/ai"
        ["reptilian"]="make -C $CIOS_ROOT/lang/reptilian"
    )

    declare -A TEST_CMDS=(
        ["skynet"]="make -C $CIOS_ROOT/lang/skynet test"
        ["seal"]="make -C $CIOS_ROOT/lang/seal test"
        ["ai-lang"]="make -C $CIOS_ROOT/lang/ai test"
        ["reptilian"]="make -C $CIOS_ROOT/lang/reptilian test"
    )

    declare -A DIRS=(
        ["skynet"]="$CIOS_ROOT/lang/skynet"
        ["seal"]="$CIOS_ROOT/lang/seal"
        ["ai-lang"]="$CIOS_ROOT/lang/ai"
        ["reptilian"]="$CIOS_ROOT/lang/reptilian"
    )

    local status=0

    # Build all components
    for component in skynet seal ai-lang reptilian; do
        if ! run_build "$component" "${DIRS[$component]}" "${BUILD_CMDS[$component]}"; then
            status=1
        fi
    done

    # Test all components
    for component in skynet seal ai-lang reptilian; do
        if ! run_test "$component" "${DIRS[$component]}" "${TEST_CMDS[$component]}"; then
            status=1
        fi
    done

    if [[ $status -eq 0 ]]; then
        log "Pipeline completed successfully"
    else
        log "Pipeline completed with errors"
    fi

    exit $status
}

main "$@"
