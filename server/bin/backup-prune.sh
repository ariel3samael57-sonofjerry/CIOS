#!/bin/bash
# Daily backup prune. Copy newest of each type to Drive first (rclone copy,
# never sync), then keep newest 5 per code-tarball prefix and paper_state
# jsons, and newest 10 journal archives. Never uploads .env or keys.
set -u
. /home/ec2-user/cios/bin/cios-admin.env
LOCK="$LOCKDIR/backup-prune.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "$(date '+%Y-%m-%d %H:%M:%S %Z') skip: already running" >>"$ADMIN_LOG"; exit 0; }

BACKUP="$CIOS/backups"
LOG="$OUT/admin/backup-prune.log"
mkdir -p "$BACKUP" "$(dirname "$LOG")"
log_p() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG" "$ADMIN_LOG"; }

# Never touch or upload these.
is_secret() {
  local b
  b="$(basename "$1")"
  case "$b" in
    .env|.env.*|*.pem|*secret*|*credential*|*token*|id_rsa*|id_ed25519*|*.key|github_token|.git-credentials|xai_key|*.p12)
      return 0 ;;
  esac
  return 1
}

# Group a filename into a type.
#  krakenbot-pre-ta-20261116T181825Z.tar.gz  -> tar:krakenbot-pre-ta
#  krakenbot-pre-paper-20261116-1628.tar.gz -> tar:krakenbot-pre-paper
#  paper_state-pre-legacy-close-....json    -> paper_state
#  krakenbot-journal-....jsonl.gz           -> journal
type_of() {
  local b
  b="$(basename "$1")"
  if is_secret "$1"; then
    echo "secret"; return
  fi
  case "$b" in
    krakenbot-journal-*.jsonl.gz|krakenbot-journal-*.jsonl.xz)
      echo "journal"; return ;;
    paper_state-*.json)
      echo "paper_state"; return ;;
    *.tar.gz|*.tgz)
      local prefix
      prefix="$(printf '%s' "$b" | sed -E 's/-(20[0-9]{6}[Tt-].*)\.(tar\.gz|tgz)$//')"
      echo "tar:${prefix}"
      return ;;
    *)
      echo "other"; return ;;
  esac
}

# Build type -> files (mtime desc) using find + sort.
declare -A FILES=()
declare -A NEWEST=()

# Collect only regular files in the backups dir (no recursion into unexpected places).
while IFS= read -r -d '' f; do
  typ="$(type_of "$f")"
  [ "$typ" = "secret" ] && { log_p "skip secret $f"; continue; }
  [ "$typ" = "other" ] && continue
  FILES["$typ"]="${FILES[$typ]:-}$f"$'\n'
done < <(find "$BACKUP" -maxdepth 1 -type f -print0)

# Sort each group by mtime descending and record newest.
types_found=()
for typ in "${!FILES[@]}"; do
  types_found+=("$typ")
  sorted="$(printf '%s' "${FILES[$typ]}" | sed '/^$/d' | xargs -r ls -1t -- 2>/dev/null)"
  FILES["$typ"]="$sorted"
  NEWEST["$typ"]="$(printf '%s' "$sorted" | head -n 1)"
done

log_p "backup-prune start; types: ${types_found[*]:-none}"

# 1. Copy the newest of each type additively to Drive (never sync, never overwrite).
copied=0
copy_failed=0
if [ ! -x "$RCLONE" ]; then
  log_p "rclone missing; will not prune (Drive copy is required first)"
  copy_failed=1
else
  if ! disk_guard 85 backup-rclone; then
    copy_failed=1
  else
    for typ in "${types_found[@]}"; do
      src="${NEWEST[$typ]}"
      [ -n "$src" ] && [ -f "$src" ] || continue
      if is_secret "$src"; then
        log_p "refusing to upload secret $src"
        continue
      fi
      # --ignore-existing: additive; do not modify a Drive file that already exists.
      if "$RCLONE" copy "$src" "$DRIVE_BACKUPS/" \
          --ignore-existing \
          --exclude '.env' --exclude '.env.*' --exclude '*.pem' --exclude '*secret*' \
          --exclude '*credential*' --exclude '*token*' --exclude 'id_rsa*' \
          --exclude 'id_ed25519*' --exclude '*.key' --exclude 'github_token' \
          --exclude '.git-credentials' --exclude 'xai_key' \
          --retries 3 2>>"$LOG"; then
        log_p "copied newest $typ: $(basename "$src") -> $DRIVE_BACKUPS/"
        copied=$((copied + 1))
      else
        log_p "FAILED Drive copy for $typ ($(basename "$src")); prune skipped for this run"
        copy_failed=1
      fi
    done
  fi
fi

if [ "$copy_failed" -ne 0 ]; then
  log_p "backup-prune: Drive copy incomplete; not deleting any local backups"
  exit 1
fi

# 2. Prune local extras.
pruned=0
kept=0
for typ in "${types_found[@]}"; do
  keep=5
  case "$typ" in
    journal) keep=10 ;;
  esac
  mapfile -t arr < <(printf '%s' "${FILES[$typ]}" | sed '/^$/d')
  n=${#arr[@]}
  if [ "$n" -le "$keep" ]; then
    kept=$((kept + n))
    log_p "$typ: $n file(s), under cap $keep, keep all"
    continue
  fi
  for i in "${!arr[@]}"; do
    f="${arr[$i]}"
    if [ "$i" -lt "$keep" ]; then
      kept=$((kept + 1))
      continue
    fi
    if is_secret "$f"; then
      continue
    fi
    rm -f -- "$f" && { log_p "pruned $typ: $(basename "$f")"; pruned=$((pruned + 1)); } \
      || log_p "failed to prune $f"
  done
  log_p "$typ: kept $keep, pruned $((n - keep))"
done
log_p "backup-prune done: uploaded $copied newest, kept $kept, pruned $pruned"
