#!/usr/bin/env bash
# CIOS EC2 test runner. Sequential, nice -n 10, no QEMU/UEFI/cross builds.
# Never touches the paper krakenbot process, its journal, .env, or keys.
set -u
umask 077

CIOS_ROOT="${CIOS_ROOT:-/home/ec2-user/cios}"
REPO="${CIOS_ROOT}/repo"
OUTDIR="${CIOS_ROOT}/out"
VENVS="${CIOS_ROOT}/venvs"
KRAKEN_DIR="${KRAKEN_DIR:-/home/ec2-user/kraken-ai-spot-bot-full-integration-1.0.0}"
PAPER_PID_EXPECTED="${PAPER_PID_EXPECTED:-$(cat "${KRAKEN_DIR}/data/bot.pid" 2>/dev/null || echo 0)}"
DATE_STAMP="$(TZ=America/New_York date +%Y-%m-%d)"
REPORT="${REPORT:-${OUTDIR}/test_report_${DATE_STAMP}.md}"
LOGDIR="${OUTDIR}/test-logs/${DATE_STAMP}"
NICE=(nice -n 10)
mkdir -p "$OUTDIR" "$VENVS" "$LOGDIR"

# Results collected as TSV: component|passed|failed|skipped|status|notes
RESULTS=()
NOTES_FAIL=()
START_TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
START_EPOCH="$(date +%s)"

ts() { TZ=America/New_York date '+%Y-%m-%d %H:%M:%S %Z'; }

say() { printf '%s\n' "$*"; }

bot_alive() {
  if kill -0 "$PAPER_PID_EXPECTED" 2>/dev/null; then
    return 0
  fi
  pgrep -f '[k]rakenbot.cli start-paper' >/dev/null 2>&1
}

assert_bot_untouched() {
  if ! bot_alive; then
    say "WARNING: paper krakenbot pid ${PAPER_PID_EXPECTED} is not running."
    return 1
  fi
  return 0
}

# Parse a pytest summary line into passed/failed/skipped.
# Handles: "N passed", "N failed", "N skipped", "N error(s)", "N xfailed", etc.
parse_pytest() {
  local text="$1"
  local passed=0 failed=0 skipped=0
  local n
  n="$(printf '%s' "$text" | grep -Eo '[0-9]+ passed' | awk '{s+=$1} END {print s+0}')"
  passed="$n"
  n="$(printf '%s' "$text" | grep -Eo '[0-9]+ failed' | awk '{s+=$1} END {print s+0}')"
  failed="$n"
  n="$(printf '%s' "$text" | grep -Eo '[0-9]+ skipped' | awk '{s+=$1} END {print s+0}')"
  skipped="$n"
  n="$(printf '%s' "$text" | grep -Eo '[0-9]+ error' | awk '{s+=$1} END {print s+0}')"
  failed=$((failed + n))
  printf '%s %s %s' "$passed" "$failed" "$skipped"
}

record() {
  # record COMPONENT PASSED FAILED SKIPPED STATUS NOTES
  local comp="$1" p="$2" f="$3" s="$4" st="$5" notes="$6"
  RESULTS+=("${comp}|${p}|${f}|${s}|${st}|${notes}")
  if [[ "$st" == "FAIL" || "$f" -gt 0 ]]; then
    NOTES_FAIL+=("${comp}: ${notes}")
  fi
}

# Run a command, log it, return exit status. Usage: run_logged NAME -- cmd...
run_logged() {
  local name="$1"; shift
  local log="${LOGDIR}/${name}.log"
  {
    echo "=== $(ts) :: $name ==="
    echo "CMD: $*"
    echo
  } >"$log"
  "${NICE[@]}" "$@" >>"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  return $rc
}

# ---------- 1. Skynet (installed workspace) ----------
run_skynet() {
  local name="skynet-installed"
  local root="${CIOS_ROOT}/skynet"
  local py="${root}/.venv/bin/python"
  local log="${LOGDIR}/${name}.log"
  if [[ ! -x "$py" ]]; then
    record "Skynet (~/cios/skynet)" 0 0 1 SKIP "venv or interpreter missing"
    return
  fi
  (
    cd "$root"
    export PYTHONPATH="$root${PYTHONPATH:+:$PYTHONPATH}"
    export SKYNET_FS_WRITE_ROOT="${SKYNET_FS_WRITE_ROOT:-${OUTDIR}}"
    "${NICE[@]}" "$py" -m pytest -q --tb=short tests
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  local counts
  counts="$(parse_pytest "$(cat "$log")")"
  local p f s
  read -r p f s <<<"$counts"
  local st=PASS notes="pytest tests/"
  if [[ $rc -ne 0 || $f -gt 0 ]]; then
    st=FAIL
    notes="pytest failed (rc=${rc}); see ${log}"
  elif [[ $((p + f + s)) -eq 0 ]]; then
    st=FAIL
    notes="pytest produced no test counts (rc=${rc})"
    f=1
  fi
  record "Skynet (~/cios/skynet)" "$p" "$f" "$s" "$st" "$notes"
}

# ---------- 2. Krakenbot paper tests ----------
run_kraken() {
  local name="krakenbot-paper"
  local dir="$KRAKEN_DIR"
  local py="${dir}/.venv/bin/python"
  local log="${LOGDIR}/${name}.log"
  if [[ ! -x "$py" ]]; then
    record "Krakenbot paper tests" 0 0 1 SKIP "venv missing at ${dir}"
    return
  fi
  assert_bot_untouched || true
  # Clean environment: do not inherit or load keys. load_dotenv(override=False)
  # will not overwrite these empty/false values if a test imports config.
  local env_file="${LOGDIR}/kraken.env"
  # Build a sanitized env without writing secrets.
  (
    cd "$dir"
    env -i \
      PATH="/usr/bin:/bin:${dir}/.venv/bin" \
      HOME="/home/ec2-user" \
      USER="ec2-user" \
      LANG="C.UTF-8" \
      LC_ALL="C.UTF-8" \
      PYTHONDONTWRITEBYTECODE="1" \
      PYTHONPATH="${dir}" \
      LIVE_TRADING="false" \
      EXECUTE_ORDERS="false" \
      KRAKEN_API_KEY="" \
      KRAKEN_API_SECRET="" \
      KRAKEN_KEY="" \
      KRAKEN_SECRET="" \
      API_KEY="" \
      API_SECRET="" \
      "${NICE[@]}" "$py" -m pytest -q --tb=short tests
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  local counts p f s st notes
  counts="$(parse_pytest "$(cat "$log")")"
  read -r p f s <<<"$counts"
  st=PASS
  notes="pytest with LIVE_TRADING=false EXECUTE_ORDERS=false and empty keys; live process not touched"
  if [[ $rc -ne 0 || $f -gt 0 ]]; then
    st=FAIL
    notes="pytest failed (rc=${rc}); see ${log}"
  elif [[ $((p + f + s)) -eq 0 ]]; then
    st=FAIL
    notes="pytest produced no test counts (rc=${rc})"
    f=1
  fi
  record "Krakenbot paper tests" "$p" "$f" "$s" "$st" "$notes"
  assert_bot_untouched || true
}

# ---------- 3. CIOS repo: static CI + host tests ----------
run_static_checks() {
  local name="cios-static-greps"
  local log="${LOGDIR}/${name}.log"
  local p=0 f=0
  : >"$log"
  cd "$REPO"
  run_one() {
    local label="$1"; shift
    echo "--- $label ---" >>"$log"
    if "$@" >>"$log" 2>&1; then
      echo "PASS $label" >>"$log"
      p=$((p + 1))
    else
      echo "FAIL $label" >>"$log"
      f=$((f + 1))
    fi
  }
  run_one "VERSION exists" test -f VERSION
  run_one "kernel/evolve.c exists" test -f kernel/evolve.c
  run_one "tools/mkupdate.c exists" test -f tools/mkupdate.c
  run_one "AIUP in evolve.h" grep -q AIUP kernel/include/evolve.h
  run_one "AISG in update_sig.h" grep -q AISG kernel/include/update_sig.h
  run_one "no CIOS-SECRET-KEY in evolve.c" sh -c '! grep -q CIOS-SECRET-KEY kernel/evolve.c'
  local st=PASS notes="CI static file checks from .github/workflows/build.yml"
  if [[ $f -gt 0 ]]; then
    st=FAIL
    notes="${f} static file check(s) failed; see ${log}"
  fi
  record "CIOS static file checks" "$p" "$f" 0 "$st" "$notes"
}

run_static_test_sh() {
  local name="cios-static-test-sh"
  local log="${LOGDIR}/${name}.log"
  (
    cd "$REPO"
    "${NICE[@]}" bash tests/static-test.sh
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  if [[ $rc -eq 0 ]]; then
    record "CIOS tests/static-test.sh" 1 0 0 PASS "legacy AIOS grep checks"
  else
    local cause="legacy tests/static-test.sh failed (rc=${rc})"
    if ! grep -q "AIOS Bootstrap Kernel" "$REPO/kernel/kernel.c"; then
      cause="stale grep for 'AIOS Bootstrap Kernel' in kernel/kernel.c (string no longer present)"
    fi
    record "CIOS tests/static-test.sh" 0 1 0 FAIL "$cause"
  fi
}

run_ena_desc() {
  local name="cios-ena-desc"
  local log="${LOGDIR}/${name}.log"
  (
    cd "$REPO"
    "${NICE[@]}" ./tests/ena-desc.sh
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  if [[ $rc -eq 0 ]]; then
    record "CIOS tests/ena-desc.sh" 1 0 0 PASS "host ENA descriptor unit test (no QEMU)"
  else
    record "CIOS tests/ena-desc.sh" 0 1 0 FAIL "rc=${rc}; see ${log}"
  fi
}

run_update_sig() {
  local name="cios-update-sig"
  local log="${LOGDIR}/${name}.log"
  (
    cd "$REPO"
    "${NICE[@]}" ./tests/update-sig.sh
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  if [[ $rc -eq 0 ]]; then
    record "CIOS tests/update-sig.sh" 1 0 0 PASS "Ed25519 update package sign/verify"
  else
    record "CIOS tests/update-sig.sh" 0 1 0 FAIL "rc=${rc}; see ${log}"
  fi
}

run_repo_skynet() {
  local name="cios-lang-skynet"
  local root="${REPO}/lang/skynet"
  local py="${CIOS_ROOT}/skynet/.venv/bin/python"
  local log="${LOGDIR}/${name}.log"
  if [[ ! -d "$root/tests" ]]; then
    record "CIOS lang/skynet" 0 0 1 SKIP "tests directory missing"
    return
  fi
  (
    cd "$root"
    export PYTHONPATH="$root"
    "${NICE[@]}" "$py" -m pytest -q --tb=short tests
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  local counts p f s st notes
  counts="$(parse_pytest "$(cat "$log")")"
  read -r p f s <<<"$counts"
  st=PASS
  notes="repo lang/skynet pytest (may differ from ~/cios/skynet)"
  if [[ $rc -ne 0 || $f -gt 0 ]]; then
    st=FAIL
    notes="pytest failed (rc=${rc}); see ${log}"
  elif [[ $((p + f + s)) -eq 0 ]]; then
    st=FAIL
    notes="pytest produced no test counts (rc=${rc})"
    f=1
  fi
  record "CIOS lang/skynet" "$p" "$f" "$s" "$st" "$notes"
}

ensure_finance_venv() {
  local venv="${VENVS}/finance"
  local py="${venv}/bin/python"
  local marker="${venv}/.deps-ok"
  if [[ -x "$py" && -f "$marker" ]]; then
    return 0
  fi
  python3.11 -m venv "$venv"
  "${NICE[@]}" "$venv/bin/python" -m pip install -U pip >/dev/null
  "${NICE[@]}" "$venv/bin/python" -m pip install --only-binary=:all: \
    -r "${REPO}/contrib/finance/requirements.txt"
  touch "$marker"
}

run_finance() {
  local name="cios-finance"
  local log="${LOGDIR}/${name}.log"
  : >"$log"
  if ! ensure_finance_venv >>"$log" 2>&1; then
    record "CIOS contrib/finance" 0 1 0 FAIL "venv or pip install failed; see ${log}"
    return
  fi
  local py="${VENVS}/finance/bin/python"
  (
    cd "${REPO}/contrib/finance"
    export PYTHONPATH="${REPO}/contrib/finance"
    "${NICE[@]}" "$py" -m pytest -q --tb=short tests
  ) >>"$log" 2>&1
  local rc=$?
  echo "=== pytest exit ${rc} :: $(ts) ===" >>"$log"
  local counts p f s
  counts="$(parse_pytest "$(cat "$log")")"
  read -r p f s <<<"$counts"
  # preflight (paper, offline)
  local pre_rc=0
  (
    cd "${REPO}/contrib/finance"
    export PYTHONPATH="${REPO}/contrib/finance"
    "${NICE[@]}" "$py" -m cios_finance preflight
  ) >>"$log" 2>&1
  pre_rc=$?
  echo "=== preflight exit ${pre_rc} :: $(ts) ===" >>"$log"
  local st=PASS notes="pytest + cios_finance preflight (paper, offline)"
  if [[ $rc -ne 0 || $f -gt 0 ]]; then
    st=FAIL
    notes="pytest failed (rc=${rc}); see ${log}"
  fi
  if [[ $pre_rc -ne 0 ]]; then
    st=FAIL
    f=$((f + 1))
    notes="${notes}; preflight failed (rc=${pre_rc})"
  else
    p=$((p + 1))
    notes="${notes}; preflight ok"
  fi
  record "CIOS contrib/finance" "$p" "$f" "$s" "$st" "$notes"
}

run_journal_tests() {
  local name="cios-journal-hooks"
  local log="${LOGDIR}/${name}.log"
  : >"$log"
  local p=0 f=0
  local tests=(
    contrib/seal/tests/test_cios_journal.py
    contrib/seal/tests/test_sealc_regression.py
    contrib/reptilian/tests/test_cios_journal.py
    contrib/ai-lang/tests/test_cios_journal.py
  )
  local t rc n tmp
  cd "$REPO"
  for t in "${tests[@]}"; do
    echo "--- python3 ${t} ---" >>"$log"
    tmp="$(mktemp)"
    if "${NICE[@]}" python3.11 "$t" >"$tmp" 2>&1; then
      rc=0
    else
      rc=$?
    fi
    cat "$tmp" >>"$log"
    n="$(grep -Eo 'Ran [0-9]+ tests' "$tmp" | awk '{s+=$2} END {print s+0}')"
    rm -f "$tmp"
    if [[ $rc -eq 0 ]]; then
      echo "PASS $t ($n tests)" >>"$log"
      p=$((p + n))
      [[ $n -eq 0 ]] && p=$((p + 1))
    else
      echo "FAIL $t (rc=${rc}, parsed ${n} tests)" >>"$log"
      if [[ $n -gt 0 ]]; then
        # If we cannot split pass/fail cheaply, count the file as failed tests
        f=$((f + n))
      else
        f=$((f + 1))
      fi
    fi
  done
  local st=PASS notes="CI static job journal/regression hooks (unittest counts)"
  if [[ $f -gt 0 ]]; then
    st=FAIL
    notes="${f} hook test(s) failed; see ${log}"
  fi
  record "CIOS journal/regression hooks" "$p" "$f" 0 "$st" "$notes"
}

run_admin_scripts() {
  local name="cios-admin-scripts"
  local log="${LOGDIR}/${name}.log"
  : >"$log"
  local p=0 f=0
  local fpath
  # Syntax-check only. Do not execute: some scripts touch AWS, ssh SGs, or the system.
  while IFS= read -r -d '' fpath; do
    echo "--- bash -n ${fpath} ---" >>"$log"
    if bash -n "$fpath" >>"$log" 2>&1; then
      p=$((p + 1))
    else
      echo "FAIL $fpath" >>"$log"
      f=$((f + 1))
    fi
  done < <(find "${REPO}/contrib/admin-scripts" -type f -name '*.sh' -print0 | sort -z)
  if [[ -f "${REPO}/contrib/admin-scripts/linux/lnx_sys_mait.py" ]]; then
    echo "--- py_compile lnx_sys_mait.py ---" >>"$log"
    if python3.11 -m py_compile "${REPO}/contrib/admin-scripts/linux/lnx_sys_mait.py" >>"$log" 2>&1; then
      p=$((p + 1))
    else
      f=$((f + 1))
    fi
  fi
  local st=PASS notes="bash -n / py_compile only; scripts were not executed"
  if [[ $f -gt 0 ]]; then
    st=FAIL
    notes="syntax errors; see ${log}"
  fi
  record "CIOS contrib/admin-scripts" "$p" "$f" 0 "$st" "$notes"
}

# ---------- 4. Languages ----------
# ---------- Krakenbot evolve: Skynet genome rules (paper only) ----------
run_evolve_skynet() {
  local name="krakenbot-evolve-skynet"
  local rules_dir="${KRAKEN_DIR}/krakenbot/evolve"
  local log="${LOGDIR}/${name}.log"
  if [[ ! -f "${rules_dir}/genome_rules_test.sky" || ! -x "${CIOS_ROOT}/bin/skynet" ]]; then
    record "Krakenbot evolve (Skynet rules)" 0 0 1 SKIP "genome_rules_test.sky or Skynet launcher missing"
    return
  fi
  ( cd "$rules_dir" && "${NICE[@]}" "${CIOS_ROOT}/bin/skynet" genome_rules_test.sky ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  local p
  p="$(grep -Eo "skynet genome rules: [0-9]+ passed" "$log" | grep -Eo "[0-9]+" | head -1)"
  if [[ $rc -eq 0 && -n "$p" ]]; then
    record "Krakenbot evolve (Skynet rules)" "$p" 0 0 PASS "genome_rules_test.sky under ~/cios/bin/skynet; Python evolve tests run in the Krakenbot suite"
  else
    record "Krakenbot evolve (Skynet rules)" "${p:-0}" 1 0 FAIL "Skynet genome rules failed (rc=${rc}); see ${log}"
  fi
}

run_drive_skynet() {
  local name="lang-skynet-drive"
  local root="${CIOS_ROOT}/languages/Skynet/Skynet v0.1"
  local py="${CIOS_ROOT}/skynet/.venv/bin/python"
  local log="${LOGDIR}/${name}.log"
  if [[ ! -d "$root/tests" ]]; then
    record "Drive Skynet v0.1" 0 0 1 SKIP "snapshot tests missing"
    return
  fi
  (
    cd "$root"
    export PYTHONPATH="$root"
    "${NICE[@]}" "$py" -m pytest -q --tb=short tests
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  local counts p f s st notes
  counts="$(parse_pytest "$(cat "$log")")"
  read -r p f s <<<"$counts"
  st=PASS
  notes="Drive language snapshot pytest"
  if [[ $rc -ne 0 || $f -gt 0 ]]; then
    st=FAIL
    notes="pytest failed (rc=${rc}); see ${log}"
  elif [[ $((p + f + s)) -eq 0 ]]; then
    st=FAIL
    notes="pytest produced no test counts (rc=${rc})"
    f=1
  fi
  record "Drive Skynet v0.1" "$p" "$f" "$s" "$st" "$notes"
}

run_seal_tree() {
  local label="$1"
  local root="$2"
  local slug="$3"
  local log="${LOGDIR}/${slug}.log"
  if [[ ! -f "${root}/sealc.py" ]]; then
    record "$label" 0 0 1 SKIP "sealc.py missing"
    return
  fi
  (
    cd "$root"
    "${NICE[@]}" python3.11 sealc.py test
  ) >"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  # Try to parse "N passed" style if sealc prints it; otherwise use exit + file count.
  local counts p f s
  counts="$(parse_pytest "$(cat "$log")")"
  read -r p f s <<<"$counts"
  if [[ $((p + f + s)) -eq 0 ]]; then
    # Count .seal tests as one suite result
    if [[ $rc -eq 0 ]]; then
      p=$(find "${root}/tests" -name '*.seal' 2>/dev/null | wc -l)
      p=${p:-1}
      [[ "$p" -eq 0 ]] && p=1
      f=0
    else
      p=0
      f=1
    fi
  fi
  local st=PASS notes="python3.11 sealc.py test"
  if [[ $rc -ne 0 || $f -gt 0 ]]; then
    st=FAIL
    notes="sealc test failed (rc=${rc}); see ${log}"
  fi
  record "$label" "$p" "$f" 0 "$st" "$notes"
}

run_ai_lang_contrib() {
  local name="contrib-ai-lang"
  local root="${REPO}/contrib/ai-lang"
  local log="${LOGDIR}/${name}.log"
  : >"$log"
  if ! command -v npm >/dev/null 2>&1; then
    record "CIOS contrib/ai-lang" 0 0 1 SKIP "npm/node not available"
    return
  fi
  (
    cd "$root"
    "${NICE[@]}" npm install --no-audit --no-fund --ignore-scripts
    "${NICE[@]}" npx tsc
    "${NICE[@]}" npm test
    # also run the python journal test already covered; plus selftest if cheap
    if [[ -f dist/benchmark/selftest.js ]]; then
      "${NICE[@]}" node dist/benchmark/selftest.js || true
    fi
  ) >>"$log" 2>&1
  local rc=$?
  echo "=== exit ${rc} :: $(ts) ===" >>"$log"
  local st=PASS notes="npm install, tsc, npm test (smoke.test.js)"
  local p=0 f=0
  if [[ $rc -eq 0 ]]; then
    p=1
    # If smoke printed counts, prefer them
    local counts
    counts="$(parse_pytest "$(cat "$log")")"
    local pp ff ss
    read -r pp ff ss <<<"$counts"
    if [[ $((pp + ff + ss)) -gt 0 ]]; then
      p=$pp; f=$ff
    fi
  else
    f=1
    st=FAIL
    notes="tsc or npm test failed (rc=${rc}); see ${log}"
  fi
  record "CIOS contrib/ai-lang" "$p" "$f" 0 "$st" "$notes"
}

run_ai_lang_release() {
  local label="$1"
  local root="$2"
  local slug="$3"
  local log="${LOGDIR}/${slug}.log"
  : >"$log"
  # Official 1.0.0 / 1.1.0 snapshots have no compiler and no real test suite.
  # 1.0.0 npm test is a placeholder echo. Do not run ecosystem / os-upgrade.
  if [[ ! -d "$root/src" ]]; then
    record "$label" 0 0 1 SKIP "src missing"
    return
  fi
  local ts_count
  ts_count="$(find "$root/src" -name '*.ts' | wc -l)"
  echo "TypeScript sources: $ts_count" >>"$log"
  ls -la "$root/src" >>"$log"
  if [[ -f "$root/package.json" ]] && grep -q 'Run phase tests after full compiler merge' "$root/package.json"; then
    echo "package.json test script is a placeholder (compiler not merged)." >>"$log"
  fi
  # Light syntax check with tsc if available (from contrib install or npx cache).
  local tsc_bin=""
  if [[ -x "${REPO}/contrib/ai-lang/node_modules/.bin/tsc" ]]; then
    tsc_bin="${REPO}/contrib/ai-lang/node_modules/.bin/tsc"
  elif command -v tsc >/dev/null 2>&1; then
    tsc_bin="$(command -v tsc)"
  fi
  if [[ -n "$tsc_bin" ]]; then
    echo "--- tsc --noEmit --pretty false --target es2020 --strict --module commonjs ---" >>"$log"
    if (
      cd "$root"
      "${NICE[@]}" "$tsc_bin" --noEmit --pretty false --target es2020 --module commonjs --strict src/*.ts
    ) >>"$log" 2>&1; then
      record "$label" 0 0 1 SKIP "no formal test suite (compiler not merged). Optional tsc --noEmit of ${ts_count} src/*.ts succeeded. ecosystem/os-upgrade not run."
      return
    else
      record "$label" 0 0 1 SKIP "no test suite (compiler not merged). Optional tsc --noEmit failed: typically missing @types/node and ./errors module. see ${log}"
      return
    fi
  fi
  record "$label" 0 0 1 SKIP "no test suite in this release (compiler not merged; npm test is a placeholder). tsc not available for a syntax check."
}

run_recon() {
  local root="${CIOS_ROOT}/languages/Recon/recon-0.6"
  if [[ ! -d "$root" ]]; then
    record "Recon 0.6" 0 0 1 SKIP "snapshot missing"
    return
  fi
  # tests.txt is a human test list; no interpreter/runner is in the snapshot.
  record "Recon 0.6" 0 0 1 SKIP "snapshot has tests.txt and .recon sources but no interpreter or test runner"
}

run_reptilian() {
  # Rust cargo tests would need rustc/cargo and a heavy compile; t3.micro has 913 MiB RAM.
  if command -v cargo >/dev/null 2>&1 && command -v rustc >/dev/null 2>&1; then
    record "Reptilian cargo tests" 0 0 1 SKIP "rustc is present but cargo test on this tree would exceed t3.micro RAM (913 MiB); not run"
  else
    record "Reptilian cargo tests (Drive 1.6.2 + contrib)" 0 0 1 SKIP "no rustc/cargo installed; compiling this workspace would exceed t3.micro RAM (913 MiB). Python journal hook was run separately."
  fi
}

skip_qemu() {
  record "CIOS QEMU/UEFI/ISO builds" 0 0 5 SKIP "skipped: tests/smoke-*.sh, ci-matrix.sh, nvme-disk.sh, uefi-image.sh, make image / make x86_64 / make test need QEMU, GRUB, OVMF, nasm and would exceed RAM/disk on t3.micro"
}

# ---------- cleanup ----------
cleanup_artifacts() {
  # Remove short-lived build outputs. Keep venvs (needed to rerun) and logs/reports.
  rm -f "${REPO}/build/ena-desc-test" \
        /tmp/cios-keygen-test /tmp/mkupdate-test /tmp/verify-update-test
  # If we created an empty build dir only for ena-desc, leave other contents alone
  # but drop the test binary. Also drop ai-lang node_modules? Keep them for reruns
  # would eat disk; remove build JS can be regenerated. Keep node_modules to make
  # reruns cheaper (~tens of MB). Remove __pycache__ in language trees we created.
  find "${CIOS_ROOT}/languages" "${REPO}/lang" "${REPO}/contrib" \
    -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
  find "${CIOS_ROOT}/skynet/tests" "${CIOS_ROOT}/skynet/skynet" \
    -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
  # finance venv is kept. Drop pip caches if huge.
  rm -rf /home/ec2-user/.cache/pip/wheels 2>/dev/null || true
}

# ---------- report ----------
write_report() {
  local end_ts end_epoch elapsed
  end_ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  # Also local (America/New_York on this box)
  local local_ts
  local_ts="$(TZ=America/New_York date '+%Y-%m-%d %H:%M:%S %Z')"
  end_epoch="$(date +%s)"
  elapsed=$((end_epoch - START_EPOCH))
  local mem disk load
  mem="$(free -h | awk '/^Mem:/ {printf "mem used %s / total %s (avail %s)", $3, $2, $7}')"
  local swap
  swap="$(free -h | awk '/^Swap:/ {printf "swap used %s / total %s", $3, $2}')"
  disk="$(df -hP / | awk 'NR==2 {printf "%s used, %s avail (%s of %s)", $3, $4, $5, $2}')"
  load="$(cut -d' ' -f1-3 /proc/loadavg)"
  local bot="running"
  if ! bot_alive; then bot="NOT RUNNING (pid ${PAPER_PID_EXPECTED} missing)"; fi

  local total_p=0 total_f=0 total_s=0
  local line comp p f s st notes
  {
    echo "# CIOS EC2 test report"
    echo
    echo "- Host: $(hostname) (Amazon Linux 2023, t3.micro)"
    echo "- Generated: ${local_ts}"
    echo "- UTC start: ${START_TS}"
    echo "- UTC end: ${end_ts}"
    echo "- Elapsed: ${elapsed}s"
    echo "- Repo: ${REPO} @ $(cd "$REPO" && git log -1 --oneline)"
    echo "- Paper krakenbot after tests: ${bot}"
    echo "- Disk: ${disk}"
    echo "- Memory: ${mem}; ${swap}"
    echo "- Load: ${load}"
    echo
    echo "Suites were run one at a time with \`nice -n 10\`. The paper bot process, its journal, \`.env\`, and keys were not modified. QEMU/UEFI/ISO/cross builds were not run."
    echo
    echo "## Results"
    echo
    echo "| Component | Passed | Failed | Skipped | Status | Notes |"
    echo "| --- | ---: | ---: | ---: | --- | --- |"
    for line in "${RESULTS[@]}"; do
      IFS='|' read -r comp p f s st notes <<<"$line"
      total_p=$((total_p + p))
      total_f=$((total_f + f))
      total_s=$((total_s + s))
      # Escape pipes in notes
      notes="${notes//|/\\|}"
      echo "| ${comp} | ${p} | ${f} | ${s} | ${st} | ${notes} |"
    done
    echo "| **Total** | **${total_p}** | **${total_f}** | **${total_s}** | | |"
    echo
    echo "## Notable failures"
    echo
    if [[ ${#NOTES_FAIL[@]} -eq 0 ]]; then
      echo "None."
    else
      local n
      for n in "${NOTES_FAIL[@]}"; do
        echo "- ${n}"
      done
    fi
    echo
    echo "## Skipped (reasons)"
    echo
    for line in "${RESULTS[@]}"; do
      IFS='|' read -r comp p f s st notes <<<"$line"
      if [[ "$st" == "SKIP" ]]; then
        echo "- **${comp}**: ${notes}"
      fi
    done
    echo
    echo "## Logs"
    echo
    echo "Per-suite logs: \`${LOGDIR}\`"
    echo
    echo "## Rerun"
    echo
    echo '```'
    echo "${CIOS_ROOT}/bin/test-all.sh"
    echo '```'
  } >"$REPORT"
  say "Report written: $REPORT"
}

main() {
  say "$(ts) test-all starting; report -> $REPORT"
  assert_bot_untouched || true

  run_skynet
  run_kraken
  run_evolve_skynet
  run_static_checks
  run_static_test_sh
  run_ena_desc
  run_update_sig
  run_repo_skynet
  run_journal_tests
  run_finance
  run_admin_scripts
  run_drive_skynet
  run_seal_tree "SEAL 3.5.0 (Drive)" "${CIOS_ROOT}/languages/Seal/SEAL-3.5.0" "lang-seal-drive"
  run_seal_tree "SEAL 3.5.0 (contrib)" "${REPO}/contrib/seal" "lang-seal-contrib"
  run_ai_lang_contrib
  run_ai_lang_release "AI lang 1.0.0 (Drive official)" "${CIOS_ROOT}/languages/AI/official-release" "lang-ai-100"
  run_ai_lang_release "AI lang 1.1.0 (Drive)" "${CIOS_ROOT}/languages/AI/release-1.1.0" "lang-ai-110"
  run_recon
  run_reptilian
  skip_qemu

  cleanup_artifacts
  write_report
  assert_bot_untouched || true
  say "$(ts) test-all finished"
}

main "$@"
