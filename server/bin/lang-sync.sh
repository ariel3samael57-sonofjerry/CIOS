#!/usr/bin/env bash
# CIOS language sync. Skynet decides what changed; this wrapper hashes trees,
# runs tests, and (only for things that pass) pushes to GitHub and copies
# additively to Google Drive.
#
# Usage: lang-sync.sh [--force TREE[,TREE...]] [--dry-run] [--skip-ci-wait]
#
# Never prints secrets. Drive is additive only (rclone copy --ignore-existing).
# GitHub: branch ec2/lang-sync-<date>, PR, wait for CI, squash-merge only if
# every check is green.
# Also runs a read-only Drive drift check each run (X1): it compares each
# Drive language folder against the local tree and flags content Drive has
# that the local tree lacks ("Drive ahead of repo") in the status note.
# The drift check never changes the sync, the plan, or last_synced.
set -euo pipefail
umask 077

# Cron has a minimal PATH.
export PATH="/usr/local/bin:/usr/bin:/bin:${HOME}/bin:${HOME}/cios/bin:${PATH:-}"
# Node is used for AI lang TypeScript checks; cron does not load nvm.
if [[ -d "${HOME}/.nvm/versions/node" ]]; then
  _nvm_latest="$(ls -1d "${HOME}/.nvm/versions/node"/v* 2>/dev/null | sort -V | tail -1)"
  if [[ -n "${_nvm_latest}" ]]; then
    export PATH="${_nvm_latest}/bin:${PATH}"
  fi
fi
export TZ=America/New_York

CIOS_ROOT="${CIOS_ROOT:-/home/ec2-user/cios}"
REPO="${REPO:-${CIOS_ROOT}/repo}"
SKYNET_ROOT="${SKYNET_ROOT:-${CIOS_ROOT}/skynet}"
LANG_ROOT="${LANG_ROOT:-${CIOS_ROOT}/languages}"
OUT_ROOT="${OUT_ROOT:-${CIOS_ROOT}/out}"
STATE_DIR="${STATE_DIR:-${CIOS_ROOT}/state/lang-sync}"
SYNC_OUT="${OUT_ROOT}/lang-sync"
RCLONE="${RCLONE:-${CIOS_ROOT}/bin/rclone}"
SKYNET_BIN="${SKYNET_BIN:-${CIOS_ROOT}/bin/skynet}"
TOKEN_FILE="${TOKEN_FILE:-${HOME}/.config/cios/github_token}"
GH_OWNER="${GH_OWNER:-ariel3samael57-sonofjerry}"
GH_REPO="${GH_REPO:-CIOS}"
GH_API="https://api.github.com"
DRIVE_REMOTE="${DRIVE_REMOTE:-gdrive:Programming Languages}"
NICE_CMD=(nice -n 10)
LOCK="${SYNC_OUT}/lang-sync.lock"
LAST_SYNCED="${STATE_DIR}/last_synced.tsv"
JOB_SKY="${SKYNET_ROOT}/jobs/lang_sync.sky"
CI_TIMEOUT_SEC="${CI_TIMEOUT_SEC:-1800}"

FORCE_TREES=""
DRY_RUN=0
SKIP_CI_WAIT=0

usage() {
  cat <<'EOF'
Usage: lang-sync.sh [--force TREE[,TREE...]] [--dry-run] [--skip-ci-wait]
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --force)
      FORCE_TREES="${2:-}"
      if [[ -z "$FORCE_TREES" ]]; then
        echo "error: --force needs a tree name" >&2
        exit 2
      fi
      shift 2
      ;;
    --force=*)
      FORCE_TREES="${1#--force=}"
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --skip-ci-wait)
      SKIP_CI_WAIT=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "error: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

mkdir -p "$SYNC_OUT" "$STATE_DIR" "${OUT_ROOT}"
exec 9>"$LOCK"
if ! flock -n 9; then
  echo "lang-sync: another run holds ${LOCK}; exiting"
  exit 0
fi

# Renice this process if we were not already started with nice.
renice -n 10 $$ >/dev/null 2>&1 || true

ts() { date '+%Y-%m-%d %H:%M:%S %Z'; }
date_ymd() { date '+%Y-%m-%d'; }
run_stamp() { date '+%Y-%m-%dT%H%M%S-ET'; }

say() { printf '%s %s\n' "$(ts)" "$*"; }

avail_gb() {
  df -P -BG / | awk 'NR==2 { gsub("G","",$4); print $4+0 }'
}

if [[ "$(avail_gb)" -lt 1 ]]; then
  say "error: less than 1 GB free on /; refusing to run"
  exit 1
fi

RUN_ID="$(run_stamp)"
DATE_YMD="$(date_ymd)"
RUN_DIR="${SYNC_OUT}/${RUN_ID}"
mkdir -p "$RUN_DIR/stage"
CURRENT_HASHES="${RUN_DIR}/current_hashes.tsv"
TREES_FILE="${RUN_DIR}/trees.tsv"
PLAN_FILE="${RUN_DIR}/plan.tsv"
DECISIONS_FILE="${RUN_DIR}/decisions.md"
STATUS_FILE="${RUN_DIR}/status.md"
META_FILE="${SYNC_OUT}/current.meta"
RUN_LAST="${RUN_DIR}/last_synced.tsv"
AUTH_DIR=""
LOG="${RUN_DIR}/run.log"

# Also tee a short pointer in the run dir.
exec > >(tee -a "$LOG") 2>&1

cleanup() {
  local rc=$?
  if [[ -n "${AUTH_DIR}" && -d "${AUTH_DIR}" ]]; then
    rm -rf "${AUTH_DIR}"
  fi
  return "$rc"
}
trap cleanup EXIT

BRANCH="ec2/lang-sync-${DATE_YMD}"

# ---------- secret / junk filters ----------
# Return 0 if the relative path should be skipped.
skip_relpath() {
  local rel="$1"
  local base
  base="$(basename -- "$rel")"
  case "$rel" in
    .venv/*|*/.venv/*|.git/*|*/.git/*|__pycache__/*|*/__pycache__/*) return 0 ;;
    node_modules/*|*/node_modules/*|.pytest_cache/*|*/.pytest_cache/*) return 0 ;;
    .bench/*|*/.bench/*|dist/*|*/dist/*|build/*|*/build/*) return 0 ;;
    *.pyc|*.pyo|*.so|*.o|*.bak|*.bak-*) return 0 ;;
  esac
  case "$base" in
    .env|.env.*|*.pem|*.key|*.p12|*.pfx|id_rsa|id_dsa|id_ecdsa|id_ed25519|authorized_keys|known_hosts|.git-credentials|github_token)
      return 0
      ;;
  esac
  local lower
  lower="$(printf '%s' "$rel" | tr '[:upper:]' '[:lower:]')"
  case "$lower" in
    *ember\ quest*|*playearn*|*play-earn*) return 0 ;;
  esac
  # Path segments that look like credentials or off-limits personal files.
  case "$lower" in
    *.secret|*secret*|*credential*|*apikey*|*api_key*) return 0 ;;
    */tax/*|*/personal/*|*/legal/*|*/medical/*) return 0 ;;
  esac
  return 1
}

skip_tree_name() {
  local name="$1"
  local lower
  lower="$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]')"
  case "$lower" in
    *ember\ quest*|*playearn*|*play-earn*) return 0 ;;
  esac
  return 1
}

# ---------- hash a tree ----------
hash_tree() {
  local tree="$1"
  local root="$2"
  local out="$3"
  if [[ ! -d "$root" ]]; then
    return 0
  fi
  # -P: do not follow symlinks. Sort for stable manifests.
  local f rel size digest
  while IFS= read -r -d '' f; do
    rel="${f#"${root}"/}"
    if skip_relpath "$rel"; then
      continue
    fi
    size="$(stat -c '%s' "$f" 2>/dev/null || echo 0)"
    digest="$(sha256sum -- "$f" | awk '{print $1}')"
    printf '%s\t%s\t%s\t%s\n' "$tree" "$rel" "$size" "$digest" >>"$out"
  done < <(find -P "$root" -type f -print0 | sort -z)
}

skynet_version() {
  local ver="0.1.1"
  if [[ -f "${SKYNET_ROOT}/VERSION" ]]; then
    ver="$(tr -d ' \t\r\n' < "${SKYNET_ROOT}/VERSION")"
  fi
  if [[ "$ver" != *-ec2 ]]; then
    printf '%s-ec2' "$ver"
  else
    printf '%s' "$ver"
  fi
}

# trees.tsv: name src github_dest drive_lang version tests
write_trees() {
  local out="$1"
  : >"$out"
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
    "skynet" "${SKYNET_ROOT}" "lang/skynet" "Skynet" "$(skynet_version)" "skynet" \
    >>"$out"

  local dir name
  if [[ -d "$LANG_ROOT" ]]; then
    for dir in "$LANG_ROOT"/*; do
      [[ -d "$dir" ]] || continue
      name="$(basename -- "$dir")"
      if skip_tree_name "$name"; then
        continue
      fi
      # Workspace Skynet is the source of truth; the languages/Skynet tree is
      # the older Drive v0.1 snapshot and is watched separately for Drive only.
      local tests=""
      case "$name" in
        Recon) tests="recon" ;;
        AI) tests="ai-ts" ;;
      esac
      printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "lang-${name}" "$dir" "" "$name" "" "$tests" \
        >>"$out"
    done
  fi

  local contrib
  if [[ -d "${REPO}/contrib" ]]; then
    for dir in "${REPO}/contrib"/*; do
      [[ -d "$dir" ]] || continue
      contrib="$(basename -- "$dir")"
      if skip_tree_name "$contrib"; then
        continue
      fi
      # finance and admin-scripts are not Programming Languages trees.
      case "$contrib" in
        finance|admin-scripts) continue ;;
      esac
      local drive_lang="" tests=""
      case "$contrib" in
        ai-lang) drive_lang="AI"; tests="ai-lang" ;;
        seal) drive_lang="Seal"; tests="seal" ;;
        reptilian) drive_lang="Reptilian"; tests="reptilian" ;;
        *) drive_lang="" ;;
      esac
      printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "contrib-${contrib}" "$dir" "contrib/${contrib}" "$drive_lang" "" "$tests" \
        >>"$out"
    done
  fi
}

say "lang-sync start run_id=${RUN_ID} dry_run=${DRY_RUN}"

# Baseline last-synced (may be empty).
if [[ -f "$LAST_SYNCED" ]]; then
  cp -f "$LAST_SYNCED" "$RUN_LAST"
  FIRST_RUN=false
else
  : >"$RUN_LAST"
  FIRST_RUN=true
  # First run: force Skynet unless the caller already passed --force.
  if [[ -z "$FORCE_TREES" ]]; then
    FORCE_TREES="skynet"
  fi
fi

write_trees "$TREES_FILE"
: >"$CURRENT_HASHES"
while IFS=$'\t' read -r name src _rest; do
  [[ -n "$name" ]] || continue
  say "hashing ${name} (${src})"
  hash_tree "$name" "$src" "$CURRENT_HASHES"
done < "$TREES_FILE"
sort -o "$CURRENT_HASHES" "$CURRENT_HASHES"

# Meta file for Skynet (stable path + a copy in the run dir).
cat >"$META_FILE" <<EOF
run_id=${RUN_ID}
date=${DATE_YMD}
time_et=$(ts)
first_run=${FIRST_RUN}
force_trees=${FORCE_TREES}
out_dir=${RUN_DIR}
current_hashes=${CURRENT_HASHES}
last_synced=${RUN_LAST}
trees=${TREES_FILE}
plan_path=${PLAN_FILE}
decision_path=${DECISIONS_FILE}
branch=${BRANCH}
EOF
cp -f "$META_FILE" "${RUN_DIR}/current.meta"

# ---------- Skynet decides ----------
say "running Skynet planner ${JOB_SKY}"
if ! "${NICE_CMD[@]}" "$SKYNET_BIN" "$JOB_SKY"; then
  say "error: Skynet planner failed"
  exit 1
fi
if [[ ! -f "$PLAN_FILE" ]]; then
  say "error: planner wrote no plan at ${PLAN_FILE}"
  exit 1
fi
say "plan:"
cat "$PLAN_FILE"

# ---------- tests + actions from the plan ----------
# Collect unique trees that need a push, and their test tags.
declare -A TREE_SRC=()
declare -A TREE_GH=()
declare -A TREE_DRIVE=()
declare -A TREE_TESTS=()
declare -A TREE_REASON=()
declare -A WANT_PUSH=()

# Bash `read` with IFS=tab collapses adjacent tabs (tab is whitespace),
# so empty TSV fields shift columns. Normalize empties to "-" first.
PLAN_PARSED="${RUN_DIR}/plan_parsed.tsv"
python3 - "$PLAN_FILE" "$PLAN_PARSED" <<'PY'
import pathlib, sys
src, dst = map(pathlib.Path, sys.argv[1:])
lines = []
for line in src.read_text(encoding="utf-8").splitlines():
    if not line.startswith(("GITHUB\t", "DRIVE\t", "SKIP\t")):
        continue
    parts = line.split("\t")
    while len(parts) < 7:
        parts.append("")
    if len(parts) > 7:
        parts = parts[:6] + ["\t".join(parts[6:])]
    parts = [p if p != "" else "-" for p in parts[:7]]
    lines.append("\t".join(parts))
dst.write_text(("\n".join(lines) + ("\n" if lines else "")), encoding="utf-8")
PY

dash_blank() {
  if [[ -z "$1" || "$1" == "-" ]]; then
    return 0
  fi
  return 1
}

while IFS=$'\t' read -r action tree src gh dest tests reason; do
  case "$action" in
    GITHUB|DRIVE|SKIP) ;;
    *) continue ;;
  esac
  [[ -n "${tree:-}" && "$tree" != "-" ]] || continue
  TREE_SRC["$tree"]="$src"
  TREE_REASON["$tree"]="$reason"
  if ! dash_blank "$tests"; then
    TREE_TESTS["$tree"]="$tests"
  fi
  if [[ "$action" == "GITHUB" ]]; then
    if ! dash_blank "$gh"; then
      TREE_GH["$tree"]="$gh"
    fi
    WANT_PUSH["$tree"]=1
  elif [[ "$action" == "DRIVE" ]]; then
    if ! dash_blank "$dest"; then
      TREE_DRIVE["$tree"]="$dest"
    fi
    WANT_PUSH["$tree"]=1
  fi
done < "$PLAN_PARSED"

run_tree_tests() {
  local tree="$1"
  local tests="${TREE_TESTS[$tree]:-}"
  local log="${RUN_DIR}/test-${tree}.log"
  if [[ -z "$tests" ]]; then
    echo "no test suite mapped; treating as N/A (Drive-only allowed, GitHub blocked)" | tee "$log"
    return 0
  fi
  say "testing ${tree} (${tests})"
  set +e
  case "$tests" in
    skynet)
      (
        cd "$SKYNET_ROOT"
        export PYTHONPATH="${SKYNET_ROOT}${PYTHONPATH:+:$PYTHONPATH}"
        export SKYNET_FS_WRITE_ROOT="${OUT_ROOT}"
        "${NICE_CMD[@]}" "${SKYNET_ROOT}/.venv/bin/python" -m pytest -q --tb=short tests
      ) >"$log" 2>&1
      ;;
    seal)
      (
        cd "${REPO}"
        "${NICE_CMD[@]}" python3 contrib/seal/tests/test_cios_journal.py
        "${NICE_CMD[@]}" python3 contrib/seal/tests/test_sealc_regression.py
      ) >"$log" 2>&1
      ;;
    ai-lang)
      (
        cd "${REPO}"
        "${NICE_CMD[@]}" python3 contrib/ai-lang/tests/test_cios_journal.py
      ) >"$log" 2>&1
      ;;
    reptilian)
      (
        cd "${REPO}"
        "${NICE_CMD[@]}" python3 contrib/reptilian/tests/test_cios_journal.py
      ) >"$log" 2>&1
      ;;
    recon)
      (
        cd "${LANG_ROOT}/Recon/recon-0.6"
        "${NICE_CMD[@]}" python3 recon.py test
      ) >"$log" 2>&1
      ;;
    ai-ts)
      # Build in a throwaway staging dir. Never write node_modules into the
      # language tree, and never upload it.
      (
        set -e
        for rel in official-release release-1.1.0; do
          src="${LANG_ROOT}/AI/${rel}"
          [[ -d "$src" ]] || continue
          stage="${RUN_DIR}/stage/ai-ts-${rel}"
          rm -rf "$stage"
          rsync -a --exclude node_modules/ --exclude dist/ --exclude .git/ "$src"/ "$stage"/
          if [[ -e "$stage/node_modules" ]]; then
            echo "refusing to build: node_modules present in staging" >&2
            exit 1
          fi
          (
            cd "$stage"
            if [[ -f package-lock.json ]]; then
              "${NICE_CMD[@]}" npm ci --ignore-scripts --no-audit --no-fund --omit=optional
            else
              "${NICE_CMD[@]}" npm install --ignore-scripts --no-audit --no-fund --omit=optional --no-package-lock
            fi
            if [[ -f tsconfig.json ]]; then
              "${NICE_CMD[@]}" npx --no-install tsc --pretty false
            fi
            echo "ai-ts ${rel}: tsc ok"
          )
          rm -rf "$stage"
        done
      ) >"$log" 2>&1
      ;;
    *)
      echo "unknown test tag: ${tests}" | tee "$log"
      set -e
      return 1
      ;;
  esac
  local rc=$?
  set -e
  tail -20 "$log" || true
  return $rc
}

declare -A TEST_OK=()
declare -A TEST_NOTE=()
for tree in "${!WANT_PUSH[@]}"; do
  if run_tree_tests "$tree"; then
    TEST_OK["$tree"]=1
    TEST_NOTE["$tree"]="passed"
    # Distinguish "no tests" for GitHub policy.
    if [[ -z "${TREE_TESTS[$tree]:-}" ]]; then
      TEST_NOTE["$tree"]="no test suite"
    fi
    say "tests ${tree}: ${TEST_NOTE[$tree]}"
  else
    TEST_OK["$tree"]=0
    TEST_NOTE["$tree"]="FAILED (see ${RUN_DIR}/test-${tree}.log)"
    say "tests ${tree}: FAILED"
  fi
done

# Allow GitHub only when a real test suite passed.
github_allowed() {
  local tree="$1"
  [[ "${TEST_OK[$tree]:-0}" == "1" ]] || return 1
  [[ -n "${TREE_TESTS[$tree]:-}" ]] || return 1
  [[ -n "${TREE_GH[$tree]:-}" ]] || return 1
  return 0
}

drive_allowed() {
  local tree="$1"
  [[ "${TEST_OK[$tree]:-0}" == "1" ]] || return 1
  [[ -n "${TREE_DRIVE[$tree]:-}" ]] || return 1
  return 0
}

# Stage a clean copy of a tree into $2.
stage_tree() {
  local src="$1"
  local dest="$2"
  rm -rf "$dest"
  mkdir -p "$dest"
  rsync -a -p --no-owner --no-group \
    --exclude '.venv/' \
    --exclude '.git/' \
    --exclude '__pycache__/' \
    --exclude 'node_modules/' \
    --exclude '.pytest_cache/' \
    --exclude '.bench/' \
    --exclude 'dist/' \
    --exclude 'build/' \
    --exclude '*.pyc' \
    --exclude '.env' \
    --exclude '.env.*' \
    --exclude '*.pem' \
    --exclude '*.key' \
    --exclude '*.p12' \
    --exclude '*.pfx' \
    --exclude '*.bak' \
    --exclude '*.bak-*' \
    --exclude '.git-credentials' \
    --exclude 'github_token' \
    "$src"/ "$dest"/
}

SECRET_NAME_RE='(^|/)\.env($|\.)|(^|/)(id_rsa|id_dsa|id_ecdsa|id_ed25519|authorized_keys|known_hosts|github_token|\.git-credentials)$|\.(pem|key|p12|pfx)$|(^|/)(\.ssh)(/|$)'

scan_staged_for_secrets() {
  local root="$1"
  local hits
  hits="$(find -P "$root" -type f -printf '%P\n' | grep -E "$SECRET_NAME_RE" || true)"
  if [[ -n "$hits" ]]; then
    echo "$hits"
    return 1
  fi
  return 0
}

# ---------- Drive (additive) ----------
DRIVE_RESULTS=()
copy_to_drive() {
  local tree="$1"
  local src="${TREE_SRC[$tree]}"
  local dest="${TREE_DRIVE[$tree]}"
  local stage="${RUN_DIR}/stage/${tree}"
  stage_tree "$src" "$stage"
  if ! scan_staged_for_secrets "$stage"; then
    DRIVE_RESULTS+=("${tree}: REFUSED (secret-like names in tree)")
    return 1
  fi
  # Never target the original Skynet v0.1 folder.
  if [[ "$dest" == *"Skynet v0.1" && "$dest" != *"Skynet v0.1."* && "$dest" != *"Skynet v0.1-"* ]]; then
    DRIVE_RESULTS+=("${tree}: REFUSED (will not write to Skynet v0.1)")
    return 1
  fi
  if [[ "$DRY_RUN" == "1" ]]; then
    DRIVE_RESULTS+=("${tree}: dry-run would copy to ${dest}")
    return 0
  fi
  say "rclone copy --ignore-existing -> ${DRIVE_REMOTE%:Programming Languages}/${dest}"
  # dest is like "Programming Languages/Skynet/Skynet v0.1.1-ec2"
  # Remote is gdrive: so full path is gdrive:Programming Languages/...
  local rclone_log="${RUN_DIR}/rclone-${tree}.log"
  if ! "${NICE_CMD[@]}" "$RCLONE" copy --ignore-existing \
      --transfers 2 --checkers 4 \
      --exclude '.venv/**' --exclude '.git/**' --exclude '__pycache__/**' \
      --exclude 'node_modules/**' --exclude '.pytest_cache/**' \
      --exclude '.env' --exclude '.env.*' --exclude '*.pem' --exclude '*.key' \
      --exclude '*.bak' --exclude '*.bak-*' \
      "$stage" "gdrive:${dest}" \
      >"$rclone_log" 2>&1; then
    DRIVE_RESULTS+=("${tree}: rclone FAILED (see ${rclone_log})")
    tail -20 "$rclone_log" || true
    return 1
  fi
  # Count remote files in the new folder (best-effort).
  local count
  count="$("${NICE_CMD[@]}" "$RCLONE" ls "gdrive:${dest}" 2>/dev/null | wc -l | tr -d ' ')"
  DRIVE_RESULTS+=("${tree}: copied to gdrive:${dest} (${count} files now listed)")
  say "drive ${tree}: gdrive:${dest} (${count} files)"
  return 0
}

for tree in "${!WANT_PUSH[@]}"; do
  if [[ -n "${TREE_DRIVE[$tree]:-}" ]]; then
    if drive_allowed "$tree"; then
      copy_to_drive "$tree" || true
    else
      DRIVE_RESULTS+=("${tree}: not copied (${TEST_NOTE[$tree]:-tests did not pass})")
    fi
  fi
done

# ---------- GitHub ----------
GH_PR_URL=""
GH_PR_NUMBER=""
GH_HEAD_SHA=""
GH_MERGE_STATUS="not attempted"
GH_CHECKS_SUMMARY=""
GH_COMMIT=""
GH_ERROR=""

prepare_auth_header() {
  if [[ ! -f "$TOKEN_FILE" ]]; then
    echo "GitHub token file missing" >&2
    return 1
  fi
  AUTH_DIR="$(mktemp -d "${RUN_DIR}/auth.XXXXXX")"
  chmod 700 "$AUTH_DIR"
  # Copy the token into a curl header file without putting it on a command line.
  python3 - "$TOKEN_FILE" "${AUTH_DIR}/headers" <<'PY'
import pathlib, sys
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
token = src.read_text(encoding="utf-8").strip()
dst.write_text("Authorization: Bearer " + token + "\n", encoding="utf-8")
dst.chmod(0o600)
PY
}

github_curl() {
  # usage: github_curl METHOD URL [json-body-file]
  local method="$1" url="$2" body="${3:-}"
  local args=(
    -sS -X "$method"
    -H @"${AUTH_DIR}/headers"
    -H "Accept: application/vnd.github+json"
    -H "X-GitHub-Api-Version: 2022-11-28"
    -w "\n%{http_code}"
  )
  if [[ -n "$body" ]]; then
    args+=(-H "Content-Type: application/json" --data-binary @"$body")
  fi
  "${NICE_CMD[@]}" curl "${args[@]}" "$url"
}

parse_http_body() {
  # Split curl output (body\ncode) into files.
  local raw="$1" body_out="$2" code_out="$3"
  python3 - "$raw" "$body_out" "$code_out" <<'PY'
import pathlib, sys
raw = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
if "\n" not in raw:
    body, code = raw, "0"
else:
    body, code = raw.rsplit("\n", 1)
pathlib.Path(sys.argv[2]).write_text(body, encoding="utf-8")
pathlib.Path(sys.argv[3]).write_text(code.strip(), encoding="utf-8")
PY
}

secret_index_in_repo() {
  # Fail if staged paths look secret.
  local files
  files="$(git -C "$REPO" diff --cached --name-only)"
  if printf '%s\n' "$files" | grep -E "$SECRET_NAME_RE" >/dev/null; then
    printf '%s\n' "$files" | grep -E "$SECRET_NAME_RE"
    return 1
  fi
  return 0
}

# Apply allowed GitHub trees onto a new branch, push, open PR, wait, maybe merge.
GH_TREES=()
for tree in "${!WANT_PUSH[@]}"; do
  if github_allowed "$tree"; then
    GH_TREES+=("$tree")
  fi
done

if [[ ${#GH_TREES[@]} -gt 0 ]]; then
  if [[ "$DRY_RUN" == "1" ]]; then
    GH_MERGE_STATUS="dry-run (would open PR for: ${GH_TREES[*]})"
  else
    if [[ ! -d "${REPO}/.git" ]]; then
      GH_ERROR="repo clone missing at ${REPO}"
      GH_MERGE_STATUS="skipped"
    elif ! git -C "$REPO" diff --quiet || ! git -C "$REPO" diff --cached --quiet; then
      GH_ERROR="repo working tree is dirty; refusing to branch"
      GH_MERGE_STATUS="skipped"
    else
      prepare_auth_header
      say "updating origin/main"
      git -C "$REPO" fetch origin main
      git -C "$REPO" checkout main
      git -C "$REPO" pull --ff-only origin main
      # If the date branch already exists remotely, suffix with time.
      if git -C "$REPO" ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1 \
         || git -C "$REPO" show-ref --verify --quiet "refs/heads/${BRANCH}"; then
        BRANCH="ec2/lang-sync-${DATE_YMD}-$(date '+%H%M')"
        say "branch already exists; using ${BRANCH}"
      fi
      git -C "$REPO" checkout -b "$BRANCH"

      for tree in "${GH_TREES[@]}"; do
        local_src="${TREE_SRC[$tree]}"
        dest_rel="${TREE_GH[$tree]}"
        dest_abs="${REPO}/${dest_rel}"
        stage="${RUN_DIR}/stage/${tree}-git"
        stage_tree "$local_src" "$stage"
        if ! scan_staged_for_secrets "$stage"; then
          GH_ERROR="secret-like names in ${tree}; skipped that tree"
          continue
        fi
        mkdir -p "$dest_abs"
        rsync -a --delete \
          --exclude '.venv/' --exclude '.git/' --exclude '__pycache__/' \
          --exclude 'node_modules/' --exclude '.pytest_cache/' \
          "$stage"/ "$dest_abs"/
        git -C "$REPO" add -- "$dest_rel"
      done

      if ! secret_index_in_repo; then
        GH_ERROR="refusing to commit: secret-like path in the index"
        git -C "$REPO" reset --hard HEAD
        git -C "$REPO" checkout main
        git -C "$REPO" branch -D "$BRANCH" >/dev/null 2>&1 || true
      elif git -C "$REPO" diff --cached --quiet; then
        GH_ERROR="nothing to commit after staging"
        git -C "$REPO" checkout main
        git -C "$REPO" branch -D "$BRANCH" >/dev/null 2>&1 || true
        GH_MERGE_STATUS="skipped (no diff)"
      else
        # Build commit / PR text.
        PR_BODY_FILE="${RUN_DIR}/pr-body.md"
        {
          echo "Skynet v0.1.1 (EC2 language sync)"
          echo
          echo "This PR was opened by \`lang-sync.sh\` on the CIOS EC2 instance after the"
          echo "server-side tests passed. It will be squash-merged only if every GitHub"
          echo "check is green."
          echo
          echo "Trees in this PR:"
          for tree in "${GH_TREES[@]}"; do
            echo "- \`${tree}\` → \`${TREE_GH[$tree]}\`: ${TREE_REASON[$tree]:-}"
          done
          echo
          echo "## Skynet v0.1.1"
          echo
          echo "The server copy of Skynet (54 tests) adds a sandboxed \`fs\` stdlib"
          echo "(\`import \"fs\"\`). Writes are locked to \`SKYNET_FS_WRITE_ROOT\`."
          echo "Credential-like paths are refused. See \`lang/skynet/STDLIB_FS.md\`."
          echo
          echo "A Drive copy is also posted additively as"
          echo "\`Programming Languages/Skynet/Skynet v0.1.1-ec2/\`. The existing"
          echo "\`Skynet v0.1\` folder is not modified."
        } >"$PR_BODY_FILE"

        git -C "$REPO" -c user.name="CIOS CENTCOMM (EC2)" \
          -c user.email="ariel3samael57-sonofjerry@users.noreply.github.com" \
          commit -m "$(cat <<'MSG'
Add Skynet v0.1.1 fs stdlib from the EC2 workspace

The server copy of Skynet adds a sandboxed fs module (import "fs"),
tests for it, and docs. Writes stay under SKYNET_FS_WRITE_ROOT.
MSG
)"
        GH_COMMIT="$(git -C "$REPO" rev-parse HEAD)"
        HOLD_PY="${HOME}/cios/queue/pr_hold.py"
        SKIP_GH_PUSH=0
        if [[ -f "$HOLD_PY" ]] && python3 "$HOLD_PY" --held; then
          python3 "$HOLD_PY" --queue \
            --source lang-sync \
            --repo "${GH_OWNER}/${GH_REPO}" \
            --worktree "$REPO" \
            --branch "$BRANCH" \
            --sha "$GH_COMMIT" \
            --title "Skynet v0.1.1: sandboxed fs stdlib (EC2 lang-sync)" \
            --body-file "$PR_BODY_FILE"
          GH_MERGE_STATUS="pr-hold: queued ${BRANCH} as ready-for-pr (no push)"
          say "$GH_MERGE_STATUS"
          SKIP_GH_PUSH=1
        fi
        if [[ "$SKIP_GH_PUSH" != "1" ]]; then
        say "pushing ${BRANCH} (${GH_COMMIT})"
        git -C "$REPO" push -u origin "HEAD:${BRANCH}"

        # Open PR.
        PAYLOAD="${RUN_DIR}/pr-payload.json"
        python3 - "$BRANCH" "$PR_BODY_FILE" "$PAYLOAD" <<'PY'
import json, pathlib, sys
head, body_path, out = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
body = body_path.read_text(encoding="utf-8")
payload = {
    "title": "Skynet v0.1.1: sandboxed fs stdlib (EC2 lang-sync)",
    "head": head,
    "base": "main",
    "body": body,
}
out.write_text(json.dumps(payload), encoding="utf-8")
PY
        RAW="${RUN_DIR}/pr-create.raw"
        github_curl POST "${GH_API}/repos/${GH_OWNER}/${GH_REPO}/pulls" "$PAYLOAD" >"$RAW"
        parse_http_body "$RAW" "${RUN_DIR}/pr-create.json" "${RUN_DIR}/pr-create.code"
        PR_CODE="$(cat "${RUN_DIR}/pr-create.code")"
        if [[ "$PR_CODE" != "201" && "$PR_CODE" != "200" ]]; then
          GH_ERROR="opening the PR failed (HTTP ${PR_CODE}); body in ${RUN_DIR}/pr-create.json"
          GH_MERGE_STATUS="not merged (PR open failed)"
        else
          GH_PR_URL="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("html_url",""))' "${RUN_DIR}/pr-create.json")"
          GH_PR_NUMBER="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("number",""))' "${RUN_DIR}/pr-create.json")"
          GH_HEAD_SHA="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print((d.get("head") or {}).get("sha") or "")' "${RUN_DIR}/pr-create.json")"
          say "opened PR ${GH_PR_URL} (head ${GH_HEAD_SHA})"

          if [[ "$SKIP_CI_WAIT" == "1" ]]; then
            GH_MERGE_STATUS="left open (--skip-ci-wait)"
          else
            say "waiting for CI (timeout ${CI_TIMEOUT_SEC}s)"
            start=$(date +%s)
            checks_json="${RUN_DIR}/checks.json"
            while true; do
              now=$(date +%s)
              if (( now - start > CI_TIMEOUT_SEC )); then
                GH_MERGE_STATUS="left open (CI wait timed out after ${CI_TIMEOUT_SEC}s)"
                GH_CHECKS_SUMMARY="timeout"
                break
              fi
              RAW="${RUN_DIR}/checks.raw"
              github_curl GET "${GH_API}/repos/${GH_OWNER}/${GH_REPO}/commits/${GH_HEAD_SHA}/check-runs?per_page=100" >"$RAW"
              parse_http_body "$RAW" "$checks_json" "${RUN_DIR}/checks.code"
              # Summarize.
              eval "$(python3 - "$checks_json" <<'PY'
import json, sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text())
runs = data.get("check_runs") or []
total = len(runs)
pending = sum(1 for r in runs if r.get("status") != "completed")
bad = []
ok = []
for r in runs:
    if r.get("status") != "completed":
        continue
    name = r.get("name") or "?"
    concl = r.get("conclusion") or "unknown"
    if concl in ("success", "skipped", "neutral"):
        ok.append(f"{name}:{concl}")
    else:
        bad.append(f"{name}:{concl}")
print(f"CHK_TOTAL={total}")
print(f"CHK_PENDING={pending}")
print(f"CHK_BAD={len(bad)}")
print("CHK_OK_LIST=" + ",".join(ok))
print("CHK_BAD_LIST=" + ",".join(bad))
PY
)"
              CHK_TOTAL=${CHK_TOTAL:-0}
              CHK_PENDING=${CHK_PENDING:-0}
              CHK_BAD=${CHK_BAD:-0}
              CHK_OK_LIST=${CHK_OK_LIST:-}
              CHK_BAD_LIST=${CHK_BAD_LIST:-}
              GH_CHECKS_SUMMARY="total=${CHK_TOTAL} pending=${CHK_PENDING} bad=${CHK_BAD} ok=${CHK_OK_LIST} failed=${CHK_BAD_LIST}"
              say "CI ${GH_CHECKS_SUMMARY}"
              if [[ "${CHK_TOTAL}" -eq 0 ]]; then
                sleep 20
                continue
              fi
              if [[ "${CHK_PENDING}" -gt 0 ]]; then
                sleep 30
                continue
              fi
              # All completed.
              if [[ "${CHK_BAD}" -eq 0 ]]; then
                say "all checks green; squash-merging PR #${GH_PR_NUMBER}"
                MERGE_PAYLOAD="${RUN_DIR}/merge-payload.json"
                python3 - "$MERGE_PAYLOAD" "$GH_PR_NUMBER" <<'PY'
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
number = sys.argv[2]
out.write_text(json.dumps({
    "merge_method": "squash",
    "commit_title": "Add Skynet v0.1.1 fs stdlib from the EC2 workspace (#%s)" % number,
    "commit_message": "Sandboxed fs stdlib (import \"fs\"), tests, and docs. Writes stay under SKYNET_FS_WRITE_ROOT.",
}), encoding="utf-8")
PY
                RAW="${RUN_DIR}/merge.raw"
                github_curl PUT "${GH_API}/repos/${GH_OWNER}/${GH_REPO}/pulls/${GH_PR_NUMBER}/merge" "$MERGE_PAYLOAD" >"$RAW"
                parse_http_body "$RAW" "${RUN_DIR}/merge.json" "${RUN_DIR}/merge.code"
                MERGE_CODE="$(cat "${RUN_DIR}/merge.code")"
                MERGED="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("merged", False))' "${RUN_DIR}/merge.json" 2>/dev/null || echo False)"
                if [[ "$MERGE_CODE" == "200" && "$MERGED" == "True" ]]; then
                  GH_MERGE_STATUS="merged (squash)"
                  say "merged PR #${GH_PR_NUMBER}"
                  git -C "$REPO" checkout main
                  git -C "$REPO" pull --ff-only origin main
                else
                  GH_MERGE_STATUS="left open (merge HTTP ${MERGE_CODE})"
                  GH_ERROR="merge did not succeed; see ${RUN_DIR}/merge.json"
                fi
              else
                GH_MERGE_STATUS="left open (CI failed: ${CHK_BAD_LIST})"
              fi
              break
            done
          fi
        fi
      fi
        fi  # SKIP_GH_PUSH
      # Leave the repo on main if we still have a local feature branch checked out
      # after a failed merge; keep the branch for inspection.
      if git -C "$REPO" rev-parse --abbrev-ref HEAD | grep -q '^ec2/lang-sync-'; then
        git -C "$REPO" checkout main || true
      fi
    fi
  fi
else
  GH_MERGE_STATUS="no GitHub trees to push"
fi

# ---------- update last-synced hashes ----------
# Record hashes for: unchanged trees, and trees we successfully pushed
# (Drive and/or merged or at least opened a PR / copied). Failed tests stay
# unsynced so the next run retries them.
update_last_synced() {
  python3 - "$LAST_SYNCED" "$CURRENT_HASHES" "$PLAN_FILE" "$RUN_DIR/last_synced_new.tsv" <<'PY'
import pathlib, sys
last_path, cur_path, plan_path, out_path = map(pathlib.Path, sys.argv[1:])

def load_hashes(path):
    trees = {}
    if not path.exists():
        return trees
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        tree, rel, size, digest = parts[0], parts[1], parts[2], parts[3]
        trees.setdefault(tree, []).append(line)
    return trees

plan_push = set()
plan_skip = set()
for line in plan_path.read_text(encoding="utf-8", errors="replace").splitlines():
    if line.startswith("GITHUB\t") or line.startswith("DRIVE\t"):
        plan_push.add(line.split("\t", 2)[1])
    elif line.startswith("SKIP\t"):
        plan_skip.add(line.split("\t", 2)[1])

# Caller writes a side file of trees that landed successfully.
ok_file = plan_path.parent / "synced_ok.txt"
ok = set()
if ok_file.exists():
    ok = {l.strip() for l in ok_file.read_text().splitlines() if l.strip()}

current = load_hashes(cur_path)
previous = load_hashes(last_path)
keep = {}
# Start from previous so failed trees retain the old baseline.
keep.update(previous)
for tree, rows in current.items():
    if tree in plan_skip or tree in ok:
        keep[tree] = rows
out_lines = []
for tree in sorted(keep):
    out_lines.extend(keep[tree])
out_path.write_text("\n".join(out_lines) + ("\n" if out_lines else ""), encoding="utf-8")
PY
  mv -f "$RUN_DIR/last_synced_new.tsv" "$LAST_SYNCED"
  cp -f "$LAST_SYNCED" "$RUN_DIR/last_synced.after.tsv"
}

# Decide which pushed trees actually landed.
: >"${RUN_DIR}/synced_ok.txt"
for tree in "${!WANT_PUSH[@]}"; do
  landed=0
  if [[ "${TEST_OK[$tree]:-0}" != "1" ]]; then
    continue
  fi
  # Drive success?
  for line in "${DRIVE_RESULTS[@]+"${DRIVE_RESULTS[@]}"}"; do
    case "$line" in
      "${tree}: copied"*|"${tree}: dry-run"*) landed=1 ;;
    esac
  done
  # GitHub: if this tree was in the PR and we either merged or opened a PR,
  # count it as synced so we do not reopen the same diff forever. If CI failed
  # we still recorded the commit; future runs should not redo it unless the
  # tree changes again. If we never opened a PR, do not mark it.
  if [[ -n "$GH_PR_URL" ]]; then
    for t in "${GH_TREES[@]+"${GH_TREES[@]}"}"; do
      if [[ "$t" == "$tree" ]]; then
        landed=1
      fi
    done
  fi
  if [[ "$landed" == "1" ]]; then
    printf '%s\n' "$tree" >>"${RUN_DIR}/synced_ok.txt"
  fi
done
if [[ "$DRY_RUN" == "1" ]]; then
  say "dry-run: leaving last_synced.tsv unchanged"
else
  update_last_synced
fi

# ---------- Drive drift check (X1) ----------
# Read-only: compare each Drive language folder against the local tree and
# flag content Drive has that the local tree lacks ("Drive ahead of repo").
# A Drive file counts as drift when the local tree has no file with the same
# content AND either (a) no local file matches it by path (a genuinely new
# file), or (b) the matching local file is older than the Drive file (a newer
# version on Drive). Same-content files match by SHA-256 regardless of path,
# so moved files do not false-positive. The sync's own outputs (CIOS-sync/
# snapshots, zips, isos, imagine_images/) are excluded. Per-language failures
# are reported, never fatal. Findings go to ${RUN_DIR}/drift-report.txt and
# the status note. Items a human has judged not to be drift are listed in
# ${STATE_DIR}/drift-ack.txt, one per line as "LangName:Drive/relative/path"
# ("#" comments allowed); acknowledged items are skipped.
DRIFT_RESULTS=()

check_drive_drift() {
  local report="${RUN_DIR}/drift-report.txt"
  local py_out rc
  set +e
  py_out="$(python3 - "$TREES_FILE" "$CURRENT_HASHES" "$report" "$RCLONE" "$REPO" "$DRIVE_REMOTE" "$STATE_DIR/drift-ack.txt" <<'PY'
import json, os, subprocess, sys
from datetime import datetime, timezone

trees_path, hashes_path, report_path, rclone, repo, drive_remote, ack_path = sys.argv[1:8]

# One-component path matches on these generic names do not count: every Rust
# crate has a lib.rs, so a bare "lib.rs" match would hide a genuinely new
# crate. Generic names need a >=2-component path match.
GENERIC_NAMES = {"lib.rs", "mod.rs", "main.rs", "README.md", "README",
                 "LICENSE", "LICENSE.md", "LICENSE.txt", "__init__.py",
                 "index.ts", "index.js", "package.json", "Cargo.toml",
                 "Makefile", ".gitignore", "CHANGELOG.md"}

def parse_trees(path):
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if not line:
                    continue
                parts = line.split("\t")
                while len(parts) < 6:
                    parts.append("")
                if parts[3]:
                    rows.append((parts[0], parts[1], parts[3]))
    except OSError:
        pass
    return rows

def priority(name):
    if name == "skynet":
        return 0
    if name.startswith("contrib-"):
        return 1
    return 2

def load_hashes(path):
    out = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                parts = line.rstrip("\n").split("\t")
                if len(parts) < 4:
                    continue
                out.setdefault(parts[0], {})[parts[1]] = parts[3]
    except OSError:
        pass
    return out

def load_ack(path):
    ack = set()
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and ":" in line:
                    ack.add(line)
    except OSError:
        pass
    return ack

def rfc3339_to_epoch(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except (ValueError, TypeError, AttributeError):
        return 0.0

def git_log_time(repo_dir, relpath):
    try:
        out = subprocess.run(
            ["git", "-C", repo_dir, "log", "-1", "--format=%ct", "--", relpath],
            capture_output=True, text=True, timeout=30)
        if out.returncode == 0 and out.stdout.strip().isdigit():
            return int(out.stdout.strip())
    except (subprocess.SubprocessError, OSError):
        pass
    return 0

def path_matches_drive(drive_path, local_rels):
    parts = drive_path.split("/")
    for i in range(len(parts)):
        suffix = "/".join(parts[i:])
        if suffix in local_rels:
            ncomp = len(parts) - i
            if ncomp >= 2 or parts[-1] not in GENERIC_NAMES:
                return suffix
    return None

def main():
    trees = parse_trees(trees_path)
    hashes = load_hashes(hashes_path)
    ack = load_ack(ack_path)
    chosen = {}
    for name, src, lang in trees:
        cur = chosen.get(lang)
        if cur is None or priority(name) < priority(cur[0]):
            chosen[lang] = (name, src)
    verdicts = []
    report_lines = ["Drive drift check", "=================", ""]
    for lang in sorted(chosen):
        name, src = chosen[lang]
        local_files = hashes.get(name, {})
        local_pairs = {(os.path.basename(rel), h) for rel, h in local_files.items()}
        local_rels = set(local_files)
        if name.startswith("contrib-"):
            tree_rel = os.path.relpath(src, repo)
            tree_newest = git_log_time(repo, tree_rel)
            newest_kind = "last commit touching %s" % tree_rel
        else:
            tree_newest = 0
            for rel in local_files:
                try:
                    mt = os.stat(os.path.join(src, rel)).st_mtime
                    if mt > tree_newest:
                        tree_newest = mt
                except OSError:
                    pass
            newest_kind = "newest local file mtime"
        remote = "%s/%s" % (drive_remote, lang)
        try:
            out = subprocess.run(
                [rclone, "lsjson", "--recursive", "--hash", remote],
                capture_output=True, text=True, timeout=120)
        except (subprocess.SubprocessError, OSError) as e:
            verdicts.append("%s: CHECK FAILED (%s)" % (lang, e))
            report_lines += ["## %s" % lang, "rclone failed: %s" % e, ""]
            continue
        if out.returncode != 0:
            err = (out.stderr or "").strip().splitlines()
            msg = err[-1] if err else "rclone exit %d" % out.returncode
            verdicts.append("%s: CHECK FAILED (%s)" % (lang, msg[:120]))
            report_lines += ["## %s" % lang, "rclone failed: %s" % msg, ""]
            continue
        try:
            entries = json.loads(out.stdout)
        except ValueError:
            verdicts.append("%s: CHECK FAILED (bad rclone JSON)" % lang)
            report_lines += ["## %s" % lang, "rclone output was not JSON", ""]
            continue
        skipped_no_hash = 0
        drive_items = {}
        for ent in entries:
            if ent.get("IsDir"):
                continue
            path = ent.get("Path", "")
            if path.split("/")[0] in ("CIOS-sync", "imagine_images"):
                continue
            if ent.get("Name", "").lower().endswith((".zip", ".iso")):
                continue
            h = (ent.get("Hashes") or {}).get("sha256", "")
            if not h:
                skipped_no_hash += 1
                continue
            key = (ent.get("Name", ""), h)
            mt = rfc3339_to_epoch(ent.get("ModTime", ""))
            prev = drive_items.get(key)
            if prev is None or mt > prev[1]:
                drive_items[key] = (path, mt, ent.get("Size", 0))
        new_files = []
        newer_diffs = []
        older_diffs = 0
        git_calls = 0
        for (base, h), (path, mt, _size) in sorted(drive_items.items()):
            if (base, h) in local_pairs:
                continue
            if ("%s:%s" % (lang, path)) in ack:
                continue
            match = path_matches_drive(path, local_rels)
            if match is None:
                new_files.append((path, mt))
                continue
            if name.startswith("contrib-"):
                if git_calls < 20:
                    local_newest = git_log_time(
                        repo, os.path.relpath(src, repo) + "/" + match)
                    git_calls += 1
                else:
                    local_newest = tree_newest
            else:
                try:
                    local_newest = os.stat(os.path.join(src, match)).st_mtime
                except OSError:
                    local_newest = tree_newest
            if mt > local_newest + 60:
                newer_diffs.append((path, mt, match))
            else:
                older_diffs += 1
        new_files.sort()
        newer_diffs.sort()
        n_drive_only = len(new_files) + len(newer_diffs) + older_diffs
        if new_files or newer_diffs:
            examples = [p for p, _ in new_files[:3]]
            examples += [p for p, _, _ in newer_diffs[:3]]
            verdicts.append(
                "%s: DRIFT - Drive has %d file(s) not in the local tree "
                "(%d new, %d newer versions, %d older versions); e.g. %s"
                % (lang, n_drive_only, len(new_files), len(newer_diffs),
                   older_diffs, ", ".join(examples[:3]) or "n/a"))
        elif n_drive_only:
            verdicts.append(
                "%s: in sync (%d Drive-only file(s), all older versions - stale/legacy)"
                % (lang, n_drive_only))
        else:
            verdicts.append("%s: in sync (0 Drive-only files)" % lang)
        report_lines.append("## %s (local tree `%s`, %s)" % (lang, name, newest_kind))
        report_lines.append("local files: %d; Drive files compared: %d; skipped (no hash): %d"
                            % (len(local_files), len(drive_items), skipped_no_hash))
        if new_files:
            report_lines.append("NEW files on Drive (%d):" % len(new_files))
            for p, mt in new_files[:50]:
                report_lines.append("  - %s (%s)" % (
                    p, datetime.fromtimestamp(mt, timezone.utc).strftime("%Y-%m-%d")))
            if len(new_files) > 50:
                report_lines.append("  ... and %d more" % (len(new_files) - 50))
        if newer_diffs:
            report_lines.append("NEWER versions on Drive (%d):" % len(newer_diffs))
            for p, mt, m in newer_diffs[:50]:
                report_lines.append("  - %s (%s) vs local %s" % (
                    p, datetime.fromtimestamp(mt, timezone.utc).strftime("%Y-%m-%d"), m))
            if len(newer_diffs) > 50:
                report_lines.append("  ... and %d more" % (len(newer_diffs) - 50))
        if older_diffs:
            report_lines.append("older versions on Drive (stale/legacy): %d" % older_diffs)
        if not new_files and not newer_diffs and not older_diffs:
            report_lines.append("no Drive-only files.")
        report_lines.append("")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    for v in verdicts:
        print(v)

main()
PY
)"
  rc=$?
  set -e
  if [[ $rc -ne 0 ]]; then
    DRIFT_RESULTS+=("drift check: FAILED to run (see ${report})")
    say "drift check failed (rc=${rc})"
    return 0
  fi
  while IFS= read -r line; do
    [[ -n "$line" ]] || continue
    DRIFT_RESULTS+=("$line")
    say "drift: ${line}"
  done <<<"$py_out"
  return 0
}

check_drive_drift || true

# ---------- status note ----------
DISK_NOW="$(df -h / | awk 'NR==2{printf "%s used of %s (%s)", $3,$2,$5}')"
{
  echo "# CIOS language sync — ${RUN_ID}"
  echo
  echo "Generated on the CIOS EC2 instance at $(ts)."
  echo
  echo "## Who did what"
  echo
  echo "- **Skynet** (\`jobs/lang_sync.sky\`) compared SHA-256 manifests and wrote the plan."
  echo "  It cannot hash files or shell out, so hashing, tests, git, and rclone stay in \`lang-sync.sh\`."
  echo "- **lang-sync.sh** ran the relevant tests, then pushed only trees that passed."
  echo
  echo "## Plan"
  echo
  echo '```'
  cat "$PLAN_FILE"
  echo '```'
  echo
  echo "## Tests"
  echo
  if [[ ${#WANT_PUSH[@]} -eq 0 ]]; then
    echo "No trees were scheduled to push."
  else
    for tree in $(printf '%s\n' "${!WANT_PUSH[@]}" | sort); do
      echo "- \`${tree}\`: ${TEST_NOTE[$tree]:-n/a}"
    done
  fi
  echo
  echo "## Google Drive (additive only; existing files were not modified or deleted)"
  echo
  if [[ ${#DRIVE_RESULTS[@]} -eq 0 ]]; then
    echo "No Drive copies in this run."
  else
    for line in "${DRIVE_RESULTS[@]}"; do
      echo "- ${line}"
    done
  fi
  echo
  echo "## Drive drift check"
  echo
  echo "Read-only comparison of each Drive language folder against the local tree."
  echo "DRIFT means Drive has files the local tree lacks (new files or newer versions)."
  echo "Detail: \`drift-report.txt\` in this run's directory."
  echo
  if [[ ${#DRIFT_RESULTS[@]} -eq 0 ]]; then
    echo "No drift check results (check did not run)."
  else
    for line in "${DRIFT_RESULTS[@]}"; do
      echo "- ${line}"
    done
  fi
  echo
  echo "## GitHub"
  echo
  echo "- Branch: \`${BRANCH}\`"
  if [[ -n "$GH_COMMIT" ]]; then
    echo "- Commit: \`${GH_COMMIT}\`"
  fi
  if [[ -n "$GH_PR_URL" ]]; then
    echo "- PR: ${GH_PR_URL}"
  else
    echo "- PR: (none)"
  fi
  echo "- CI: ${GH_CHECKS_SUMMARY:-n/a}"
  echo "- Merge: ${GH_MERGE_STATUS}"
  if [[ -n "$GH_ERROR" ]]; then
    echo "- Note: ${GH_ERROR}"
  fi
  echo
  echo "## Disk"
  echo
  echo "${DISK_NOW}. The \`Skynet v0.1\` Drive folder was not touched."
} >"$STATUS_FILE"

# Upload status as a *new* file; never overwrite an existing log name.
STATUS_REMOTE_NAME="${RUN_ID}.md"
STATUS_UPLOAD="${RUN_DIR}/upload-log"
mkdir -p "$STATUS_UPLOAD"
cp -f "$STATUS_FILE" "${STATUS_UPLOAD}/${STATUS_REMOTE_NAME}"
if [[ "$DRY_RUN" != "1" ]]; then
  say "uploading status log to Drive CIOS-sync-log/${STATUS_REMOTE_NAME}"
  if ! "${NICE_CMD[@]}" "$RCLONE" copy --ignore-existing \
      "${STATUS_UPLOAD}/${STATUS_REMOTE_NAME}" \
      "gdrive:Programming Languages/CIOS-sync-log/" \
      >"${RUN_DIR}/rclone-status.log" 2>&1; then
    say "warning: status log upload failed (see ${RUN_DIR}/rclone-status.log)"
  fi
fi

# Keep a rolling copy of the latest status in out/.
cp -f "$STATUS_FILE" "${OUT_ROOT}/lang_sync_last_run.md"

say "lang-sync finished. status=${STATUS_FILE}"
say "GitHub: ${GH_PR_URL:-none}  merge=${GH_MERGE_STATUS}"
exit 0
