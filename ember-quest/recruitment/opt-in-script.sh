#!/usr/bin/env bash
# Ember Quest Tester Opt-In Validation Script
# Paper/testnet only. No secrets. No external submission.
# Run locally; output pasted into GitHub issue comment for approval.

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error() { echo -e "${RED}[ERR ]${NC} $*"; }

GH_HANDLE="${1:-}"
if [[ -z "$GH_HANDLE" ]]; then
    log_error "Usage: $0 <github-handle>"
    exit 1
fi

RESULTS_DIR="test-results/$GH_HANDLE"
mkdir -p "$RESULTS_DIR"
LOG_FILE="$RESULTS_DIR/opt-in-validation.log"
exec > >(tee -a "$LOG_FILE") 2>&1

log_info "=== Ember Quest Opt-In Validation for @$GH_HANDLE ==="
log_info "Timestamp: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
log_info "Host: $(uname -srmo)"

# 1. Toolchain check
check_tool() {
    local cmd="$1" min_ver="$2" ver_flag="${3:---version}"
    if command -v "$cmd" >/dev/null; then
        local ver=$($cmd $ver_flag 2>/dev/null | head -1)
        log_info "  $cmd: $ver"
        return 0
    else
        log_error "  $cmd: NOT FOUND (required >= $min_ver)"
        return 1
    fi
}

TOOLCHAIN_OK=1
check_tool gcc 11 || TOOLCHAIN_OK=0
check_tool clang 13 || TOOLCHAIN_OK=0
check_tool cmake 3.20 || TOOLCHAIN_OK=0
check_tool python3 3.10 || TOOLCHAIN_OK=0
check_tool qemu-system-x86_64 7.0 || TOOLCHAIN_OK=0
check_tool git 2.30 || TOOLCHAIN_OK=0
check_tool make 4.3 || TOOLCHAIN_OK=0
check_tool sha256sum 8.0 || TOOLCHAIN_OK=0

# 2. CIOS source checkout
if [[ -d "cios-kernel" ]]; then
    log_info "CIOS source: present"
    cd cios-kernel
    GIT_SHA=$(git rev-parse HEAD)
    GIT_BRANCH=$(git rev-parse --abbrev-ref HEAD)
    log_info "  Commit: $GIT_SHA"
    log_info "  Branch: $GIT_BRANCH"
    cd ..
else
    log_warn "CIOS source: not found (will clone in build step)"
    GIT_SHA="pending"
    GIT_BRANCH="pending"
fi

# 3. Build verification (dry-run configure)
log_info "=== Build Configuration Check ==="
if [[ -d "cios-kernel" ]]; then
    cd cios-kernel
    if [[ -f "CMakeLists.txt" ]]; then
        log_info "CMakeLists.txt: found"
        mkdir -p build-check && cd build-check
        if cmake .. -DCMAKE_BUILD_TYPE=Debug 2>&1 | tail -5; then
            log_info "CMake configure: PASS"
        else
            log_error "CMake configure: FAIL"
            TOOLCHAIN_OK=0
        fi
        cd ../..
    else
        log_error "CMakeLists.txt: NOT FOUND"
        TOOLCHAIN_OK=0
    fi
fi

# 4. QEMU smoke test (kernel boot to prompt, 30s timeout)
log_info "=== QEMU Boot Smoke Test ==="
if [[ -f "cios-kernel/build/kernel.elf" ]]; then
    timeout 30 qemu-system-x86_64 \
        -kernel cios-kernel/build/kernel.elf \
        -nographic -no-reboot \
        -monitor none -serial stdio \
        2>&1 | head -20 || true
    log_info "QEMU boot attempt: completed (check output for prompt)"
else
    log_warn "kernel.elf not built yet; skipping boot test"
fi

# 5. Artifact checksums (if built)
log_info "=== Artifact Checksums ==="
for artifact in cios-kernel/build/kernel.elf cios-kernel/build/initrd.tar; do
    if [[ -f "$artifact" ]]; then
        sha256sum "$artifact" | tee -a "$RESULTS_DIR/artifacts.sha256"
    else
        log_warn "$artifact: not present"
    fi
done

# 6. Guard compliance check
log_info "=== Guard Compliance ==="
GUARD_OK=1
for guard in PaperGuard margin correlation live-switch; do
    if grep -r "$guard" cios-kernel/include/ cios-kernel/kernel/ 2>/dev/null | grep -v ".git" >/dev/null; then
        log_info "  $guard: present in source"
    else
        log_warn "  $guard: not found (verify manually)"
    fi
done

# 7. Generate opt-in token
OPTIN_TOKEN=$(cat <<EOF
EMBER-QUEST-OPTIN-V1
handle: $GH_HANDLE
timestamp: $(date -u +%Y-%m-%dT%H:%M:%SZ)
host: $(uname -srmo)
git_sha: $GIT_SHA
git_branch: $GIT_BRANCH
toolchain_ok: $TOOLCHAIN_OK
guard_ok: $GUARD_OK
EOF
)

echo "$OPTIN_TOKEN" | tee "$RESULTS_DIR/optin-token.txt"
log_info "=== Opt-In Token (paste into GitHub issue) ==="
cat "$RESULTS_DIR/optin-token.txt"

if [[ $TOOLCHAIN_OK -eq 1 ]]; then
    log_info "VALIDATION: PASSED - Ready for approval"
    exit 0
else
    log_error "VALIDATION: FAILED - Fix toolchain issues before opt-in"
    exit 1
fi

