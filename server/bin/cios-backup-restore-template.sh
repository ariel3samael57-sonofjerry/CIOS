#!/bin/bash
# Restore cios-worker-1 (CIOS) onto a fresh Ubuntu 26.04 host (e.g. a new
# Kamatera instance, or a local QEMU VM). Run as root. Expects the backup set
# in the current directory (or set BACKUP_DIR).
#   cios-worker-1-backup-YYYYMMDD.tar.gz          (main backup, date-stamped)
#   cios-worker-1-secrets-YYYYMMDD.tar.gz.gpg     (secrets archive; the filename
#                                                    keeps the date it was BUILT,
#                                                    which may be older than the
#                                                    main backup — it is carried
#                                                    forward unchanged until the
#                                                    secrets files change)
#   SHA256SUMS.txt
# Does NOT touch AWS, does NOT create any cloud resources. Restores files only.
#
# What this restore re-creates (beyond the files in the tarball):
#   - System packages: python3, git, sqlite3, curl, gnupg, ca-certificates,
#     + (real restore only) build tools, golang-go, wireguard, nodejs, ufw,
#     cppcheck, and python3.11 via the deadsnakes PPA (the in-tree venvs are
#     tied to /usr/bin/python3.11, which is NOT in Ubuntu 26.04's repos).
#   - Rust toolchain via rustup (stable + clippy component + cargo-tarpaulin,
#     best effort). The host gate BLOCKS when ruff/cppcheck/clippy is missing,
#     so these are required, not optional. Apt has no clippy package.
#   - The gitea system user/group (uid 999 / gid 987) — the gitea service
#     runs as User=gitea and will not start without it.
#   - The 2 GB swapfile + /etc/fstab entry + vm.swappiness=10 (the 7B model
#     spills to swap; without it the box OOMs on a 7B failover).
#   - ufw rules (22/tcp SSH, 51820/udp WireGuard) + enable.
#   - Root linger (loginctl enable-linger root) so the systemd user timers
#     (the whole scheduler, incl. the daily backup timer) run at boot.
#   - WireGuard mesh (wg-quick@wg0) once the secrets are decrypted.
#   - Both models from Hugging Face (official Qwen repos, sha256-verified)
#     + the Reptilian LoRA (private repo, needs the HF token from secrets).
#   - The krakenbot venv is IN the backup; it is verified here and rebuilt
#     from requirements.txt if its python is broken.
#
# TEST MODE: set BACKUP_TEST_MODE=1 to run a local verification restore.
#   - Skips the secrets decrypt (no passphrase available in test mode).
#     Services that need API keys will not fully function in the test VM;
#     the file restore, service startup, queue.db, models, and crontab are
#     still verified. The secrets archive itself is verified separately by
#     sha256 + a GPG structure check (gpg --list-packets, no passphrase).
#   - Installs only the essential packages (skips the heavy build toolchain,
#     rustup, deadsnakes/python3.11, wireguard, ufw — those are verified by
#     the package install on a real restore, not by the QEMU test).
#   - Downloads only the current models (Qwen2.5-Coder-3B + Qwen2.5-Coder-7B).
#     The Reptilian LoRA is private and needs the HF token (from hf.env,
#     which lives in the secrets archive) — it is skipped in test mode and
#     re-downloaded post-restore in a real restore.
#   - The WireGuard mesh and ufw are NOT started in test mode (no secrets,
#     and the VM is destroyed after the test).
set -euo pipefail
# The restore script ships inside the backup set, so its own directory is
# the set directory. Default BACKUP_DIR to it, NOT pwd: the QEMU test
# launches this script from the VM user's home, and a pwd default made
# the archive glob miss, so set -e + pipefail exited silently (the ls
# stderr goes to /dev/null) before the first echo (Dec 1: restore.log
# stayed 0 bytes, the test polled a dead restore for ~25 min).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="${BACKUP_DIR:-$SCRIPT_DIR}"
TEST_MODE="${BACKUP_TEST_MODE:-0}"

# Resolve the archives by glob (date-independent). The || true keeps a
# no-match glob from killing the script via pipefail; the precondition
# checks below then fail loudly with a clear message.
MAIN="$(ls "$BACKUP_DIR"/cios-worker-1-backup-*.tar.gz 2>/dev/null | head -n 1 || true)"
SECRETS="$(ls "$BACKUP_DIR"/cios-worker-1-secrets-*.tar.gz.gpg 2>/dev/null | head -n 1 || true)"

echo "=== preconditions ==="
[ "$(id -u)" -eq 0 ] || { echo "run as root"; exit 1; }
grep -q 'Ubuntu 26.04' /etc/os-release || echo "WARNING: not Ubuntu 26.04 — proceeding anyway, check compatibility"
[ -n "$MAIN" ] && [ -f "$MAIN" ] || { echo "missing main backup cios-worker-1-backup-*.tar.gz"; exit 1; }
[ -n "$SECRETS" ] && [ -f "$SECRETS" ] || { echo "missing secrets archive cios-worker-1-secrets-*.tar.gz.gpg"; exit 1; }
echo "main:    $MAIN"
echo "secrets: $SECRETS"
[ "$TEST_MODE" = "1" ] && echo "TEST MODE: secrets decrypt skipped (no passphrase in test mode)"
echo "=== verify checksums ==="
( cd "$BACKUP_DIR" && sha256sum -c SHA256SUMS.txt )
echo "=== install prerequisites ==="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
if [ "$TEST_MODE" = "1" ]; then
  # Essential packages only (speed under TCG; the heavy build toolchain is
  # not needed to RUN the restored system, only to build Reptilian/Go code).
  apt-get install -y -qq python3 python3-pip git sqlite3 curl gnupg tar gzip ca-certificates 2>&1 | tail -2 || true
else
  apt-get install -y -qq python3 python3-pip git sqlite3 curl gnupg tar gzip ca-certificates \
    build-essential pkg-config libssl-dev ccache golang-go \
    wireguard nodejs ufw cppcheck software-properties-common 2>&1 | tail -2 || true
  echo "=== python3.11 via deadsnakes PPA (in-tree venvs need it) ==="
  # Ubuntu 26.04 does not ship python3.11; the krakenbot/skynet/local-evm
  # venvs are tied to /usr/bin/python3.11. The PPA config is also in the
  # backup (etc/apt/sources.list.d/), but re-adding it here is the robust
  # path if that file is ever missing.
  add-apt-repository -y ppa:deadsnakes/ppa 2>&1 | tail -2 || echo "WARNING: could not add deadsnakes PPA (python3.11 may be unavailable)"
  apt-get update -qq 2>&1 | tail -1 || true
  apt-get install -y -qq python3.11 python3.11-venv 2>&1 | tail -2 || echo "WARNING: python3.11 install failed — the in-tree venvs will not run until it is installed"
  echo "=== Rust toolchain via rustup (cargo + clippy + tarpaulin) ==="
  # Apt has no clippy package, and the host gate BLOCKS when clippy is
  # missing ("a missing tool also blocks — never silently skipped").
  # rustup is what the live box uses; it provides cargo, rustc, clippy.
  # (Apt rustc/cargo are deliberately NOT installed: an apt cargo on PATH
  # would shadow rustup's cargo, and `cargo clippy` would then fail.)
  if [ ! -x "$HOME/.cargo/bin/cargo" ]; then
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --default-toolchain stable 2>&1 | tail -3 || echo "WARNING: rustup install failed — Rust gate checks will block until it is installed"
  fi
  if [ -x "$HOME/.cargo/bin/cargo" ]; then
    export PATH="$HOME/.cargo/bin:$PATH"
    "$HOME/.cargo/bin/rustup" component add clippy 2>&1 | tail -1 || echo "WARNING: rustup clippy component failed to install"
    "$HOME/.cargo/bin/cargo" install cargo-tarpaulin 2>&1 | tail -1 || echo "NOTE: cargo-tarpaulin install failed (best effort; Reptilian coverage measurement needs it)"
  fi
fi
echo "=== create the gitea system user/group (before extraction) ==="
# The gitea service runs as User=gitea (uid 999, gid 987). A fresh server
# has no such user, so the service would fail to start. Create it first so
# the extracted files land with the right ownership.
if ! getent group gitea >/dev/null 2>&1; then
  groupadd -g 987 gitea 2>/dev/null || groupadd gitea || echo "WARNING: could not create gitea group"
fi
if ! id -u gitea >/dev/null 2>&1; then
  useradd -u 999 -g gitea -d /var/lib/gitea -s /bin/bash gitea 2>/dev/null || \
    useradd -g gitea -d /var/lib/gitea -s /bin/bash gitea || echo "WARNING: could not create gitea user"
fi
echo "=== extract main backup to / ==="
tar -xzf "$MAIN" -C /
# Fix up ownership that depends on the gitea user existing.
chown -R gitea:gitea /var/lib/gitea /etc/gitea 2>/dev/null || true
chmod 750 /etc/gitea 2>/dev/null || true
chmod 640 /etc/gitea/app.ini 2>/dev/null || true
if [ "$TEST_MODE" = "1" ]; then
  echo "=== TEST MODE: skipping secrets decrypt (no passphrase) ==="
  echo "NOTE: services needing API keys will not fully function in this test VM."
  echo "The secrets archive was verified by sha256 + GPG structure check before this run."
else
  echo "=== decrypt + extract secrets (prompts for the passphrase) ==="
  gpg --batch --yes --pinentry-mode loopback --decrypt "$SECRETS" | tar -xzf - -C /
  chmod 600 /root/.config/cios/* /root/.config/rclone/rclone.conf /etc/wireguard/privatekey 2>/dev/null || true
  chown -R gitea:gitea /etc/gitea 2>/dev/null || true
  chmod 750 /etc/gitea 2>/dev/null || true
  chmod 640 /etc/gitea/app.ini 2>/dev/null || true
fi
echo "=== verify /usr/local tools restored (gitea, solc, ruff, coverage, pytest) ==="
# These live in /usr/local/bin (+ /usr/local/lib/python3.14/dist-packages)
# and are in the backup. If restoring from an older backup that predates
# them, fall back to re-downloading the exact versions.
if [ ! -x /usr/local/bin/gitea ]; then
  echo "gitea binary missing — downloading 28.4.0 from dl.gitea.com ..."
  curl -sL --retry 3 -o /usr/local/bin/gitea https://dl.gitea.com/gitea/28.4.0/gitea-28.4.0-linux-amd64 && chmod +x /usr/local/bin/gitea || echo "FAILED to download gitea (install it manually: https://dl.gitea.com/gitea/28.4.0/gitea-28.4.0-linux-amd64)"
  GOT="$(sha256sum /usr/local/bin/gitea 2>/dev/null | awk '{print $1}' || true)"
  [ "$GOT" = "154e775bd6bb589fc14cd93a689d8fbc64090aaa3ec537f0e3af298b13c6d386" ] && echo "gitea sha256 OK" || echo "WARNING: gitea sha256 mismatch (got $GOT)"
fi
if [ ! -x /usr/local/bin/solc ]; then
  echo "solc missing — downloading 0.8.39 ..."
  curl -sL --retry 3 -o /usr/local/bin/solc https://github.com/ethereum/solidity/releases/download/v0.8.39/solc-static-linux && chmod +x /usr/local/bin/solc || echo "FAILED to download solc (install it manually)"
fi
if [ ! -x /usr/local/bin/ruff ]; then
  echo "ruff missing — downloading 0.17.6 ..."
  curl -sL --retry 3 -o /tmp/ruff.tgz https://github.com/astral-sh/ruff/releases/download/0.17.6/ruff-x86_64-unknown-linux-gnu.tar.gz && tar -xzf /tmp/ruff.tgz -C /tmp && cp /tmp/ruff /usr/local/bin/ruff && chmod +x /usr/local/bin/ruff || echo "FAILED to download ruff (install it manually)"
fi
for t in gitea solc ruff; do
  if [ -x "/usr/local/bin/$t" ]; then echo "have $t: $(/usr/local/bin/$t --version 2>&1 | head -1)"; else echo "MISSING $t (host gate will block without it)"; fi
done
if ! python3 -c "import coverage, pytest, dotenv" 2>/dev/null; then
  echo "coverage/pytest/python-dotenv missing from system python — installing via pip ..."
  pip install -q --break-system-pep668 coverage pytest pytest-cov python-dotenv 2>&1 | tail -1 || echo "WARNING: pip install of coverage/pytest/dotenv failed (host gate needs them)"
fi
echo "=== re-create swap (2 GB, same as the live box) ==="
# The 7B model spills to swap; without it the box OOMs on a 7B failover.
# Idempotent: skips if /swapfile already exists and is active.
if [ ! -f /swapfile ]; then
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null 2>&1 && echo "swapfile created" || echo "WARNING: could not create /swapfile"
fi
swapon /swapfile 2>/dev/null || true
grep -q "^/swapfile " /etc/fstab 2>/dev/null || echo "/swapfile none swap sw 0 0" >> /etc/fstab
if [ ! -f /etc/sysctl.d/99-cios-swap.conf ]; then
  echo "vm.swappiness=10" > /etc/sysctl.d/99-cios-swap.conf
fi
sysctl -p /etc/sysctl.d/99-cios-swap.conf 2>/dev/null || sysctl -w vm.swappiness=10 2>/dev/null || true
swapon --show 2>/dev/null | head -3 || true
echo "=== restore root crontab ==="
if [ -f /backup-info/root-crontab.txt ]; then
  crontab /backup-info/root-crontab.txt && echo "crontab restored from /backup-info/root-crontab.txt" || echo "WARNING: crontab restore failed (file is at /backup-info/root-crontab.txt — run: crontab /backup-info/root-crontab.txt)"
else
  echo "WARNING: /backup-info/root-crontab.txt not found — root crontab NOT restored (it is in the backup as backup-info/root-crontab.txt)"
fi
if [ "$TEST_MODE" != "1" ]; then
  echo "=== firewall (ufw): allow SSH + WireGuard, then enable ==="
  ufw allow 22/tcp comment 'SSH key-only' 2>/dev/null || ufw allow 22/tcp || true
  ufw allow 51820/udp comment 'WireGuard (do not remove)' 2>/dev/null || ufw allow 51820/udp || true
  ufw --force enable 2>&1 | tail -1 || echo "WARNING: ufw enable failed (check manually: ufw status)"
fi
echo "=== root linger (systemd user timers must survive boot) ==="
# The scheduler (incl. the daily backup timer) runs as root user units.
# Without linger they stop when the session ends and never start at boot.
loginctl enable-linger root 2>/dev/null || true
systemctl start user@0.service 2>/dev/null || true
echo "=== systemd: reload + enable ==="
systemctl daemon-reload || true
systemctl enable gitea.service krakenbot-paper.service cios-agent.service cios-ubuntu-feeder.service cios-ubuntu-feeder.timer 2>/dev/null || true
# WireGuard mesh: only if the secrets were decrypted (wg0.conf exists).
if [ -f /etc/wireguard/wg0.conf ]; then
  systemctl enable wg-quick@wg0.service 2>/dev/null || true
  systemctl start wg-quick@wg0.service 2>/dev/null || echo "NOTE: wg-quick@wg0 did not start (check wg0.conf + the EC2 peer; the mesh needs the EC2 side up too)"
else
  echo "NOTE: /etc/wireguard/wg0.conf not present (test mode skips secrets) — WireGuard mesh not started here"
fi
# user scheduler units (run as root user)
systemctl --user daemon-reload 2>/dev/null || true
echo "=== re-download models from Hugging Face (free, public GGUF) ==="
# Uses the restored HF token in /root/.config/cios/hf.env if present.
if [ -f /root/.config/cios/hf.env ]; then set -a; . /root/.config/cios/hf.env; set +a; fi
mkdir -p /root/cios/models
# Current models (2026-11-29): Qwen2.5-Coder-3B (default) + Qwen2.5-Coder-7B (hybrid
# failover). The older models (Llama-3.2-3B, Qwen2.5-1.5B, Qwen2.5-3B-Instruct,
# SmolLM2) were deleted from the live system and are NOT re-downloaded.
# BOTH come from the official Qwen repos (not bartowski — bartowski builds differ:
# bartowski 3B Q4_K_M is 1,929,903,360 bytes vs the official 2,104,932,800).
dl() { # dl <repo> <repo-filename> <local-filename> <expected-sha256-or-empty>
  local repo="$1" rfile="$2" lfile="$3" want="$4"
  if [ -f "/root/cios/models/$lfile" ]; then echo "have $lfile"; return; fi
  python3 /root/cios/bin/model_publisher_guard.py check "$repo" || { echo "BLOCKED $repo by publisher guard"; return; }
  echo "downloading $lfile from $repo ..."
  curl -sL --retry 3 --retry-delay 5 -o "/root/cios/models/$lfile" "https://huggingface.co/${repo}/resolve/main/${rfile}" \
    && echo "downloaded $lfile" || { echo "FAILED $lfile (re-download it manually from https://huggingface.co/$repo)"; return; }
  if [ -n "$want" ]; then
    local got
    got="$(sha256sum "/root/cios/models/$lfile" | awk '{print $1}' || true)"
    if [ "$got" = "$want" ]; then echo "sha256 OK $lfile"; else echo "SHA256 MISMATCH $lfile (got $got, want $want)"; fi
  fi
}
dl Qwen/Qwen2.5-Coder-3B-Instruct-GGUF qwen2.5-coder-3b-instruct-q4_k_m.gguf qwen2.5-coder-3b-instruct-q4_k_m.gguf 724fb256bec1ff062b2f65e4569e871ad2e95ab2a3989723d1769c54294730b7
dl Qwen/Qwen2.5-Coder-7B-Instruct-GGUF qwen2.5-coder-7b-instruct-q4_k_m.gguf qwen2.5-coder-7b-instruct-q4_k_m.gguf 509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c
if [ "$TEST_MODE" = "1" ]; then
  echo "TEST MODE: skipping Reptilian LoRA (private repo, needs HF token from secrets)"
else
  # Reptilian LoRA adapter (private repo, needs the HF token)
  python3 /root/cios/bin/model_publisher_guard.py check arielsamael/cios-reptilian-lora || exit 2
  pip install -q huggingface_hub 2>&1 | tail -1 || true
  python3 -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='arielsamael/cios-reptilian-lora', local_dir='/root/cios/models/reptilian-lora')" \
    && echo "ok reptilian-lora" || echo "FAILED reptilian-lora (needs HF token; repo arielsamael/cios-reptilian-lora)"
fi
echo "=== venvs (in the backup — verify, rebuild only if broken) ==="
# The in-tree venvs (krakenbot, skynet, local-evm) are in the backup and are
# tied to /usr/bin/python3.11. Verify each one actually runs; the krakenbot
# venv is load-bearing (the krakenbot-paper service ExecStarts it).
for v in /root/cios/krakenbot/.venv /root/cios/skynet/.venv /root/cios/opt/local-evm/venv; do
  if [ -x "$v/bin/python" ] && "$v/bin/python" -c "import sys; sys.exit(0)" 2>/dev/null; then
    echo "venv ok: $v ($("$v/bin/python" --version 2>&1))"
  else
    echo "venv BROKEN or unusable: $v"
    if [ "$v" = "/root/cios/krakenbot/.venv" ] && [ "$TEST_MODE" != "1" ] && [ -x /usr/bin/python3.11 ]; then
      echo "rebuilding krakenbot venv from requirements.txt ..."
      rm -rf /root/cios/krakenbot/.venv
      /usr/bin/python3.11 -m venv /root/cios/krakenbot/.venv && \
        /root/cios/krakenbot/.venv/bin/pip install -q -r /root/cios/krakenbot/requirements.txt && \
        echo "krakenbot venv rebuilt" || echo "WARNING: krakenbot venv rebuild failed (the paper bot will not start until it is rebuilt)"
    elif [ "$TEST_MODE" = "1" ]; then
      echo "NOTE: test mode skips python3.11 install, so the venv cannot be verified here — it is verified on a real restore"
    else
      echo "NOTE: $v needs manual attention (see the reinstall guide)"
    fi
  fi
done
echo "=== venvs NOT in the backup (auxiliary tools — re-create on demand) ==="
echo "hf-venv, browser-venv, kaggle-venv under /root/.config/cios/ were not backed up."
echo "They belong to auxiliary tools (LoRA sync, Colab browser, Kaggle), not to the"
echo "core services. Rebuild them with the project's setup steps if you need those"
echo "tools (see the reinstall guide; hf-venv is ~6 GB: torch + transformers)."
echo "=== start services ==="
systemctl start gitea.service krakenbot-paper.service cios-agent.service 2>/dev/null || true
systemctl start cios-ubuntu-feeder.timer 2>/dev/null || true
echo "=== verification checklist (same R4-R8 checks the QEMU test uses) ==="
VFAIL=0
# R4 key files present. NOTE: dev-cycle on Ubuntu is driven by
# cios-ubuntu-feeder + crontab, NOT a cios-dev-cycle systemd user
# unit (that unit does not exist on the real server), so R4 checks
# the feeder's system unit instead (fixed 2026-12-01).
MISSING=""
for f in /root/cios/bin/cq /root/cios/queue/queue.db /root/cios/bin/cios-agent /root/cios/bin/cios-hourly-digest /root/cios/knowledge /root/cios/scheduler/schedule.ini /etc/systemd/system/cios-ubuntu-feeder.service /etc/systemd/system/krakenbot-paper.service /etc/systemd/system/cios-agent.service /var/lib/gitea; do
  [ -e "$f" ] || MISSING="$MISSING $f"
done
if [ -z "$MISSING" ]; then echo "R4 files-present: PASS"; else echo "R4 files-present: FAIL missing:$MISSING"; VFAIL=$((VFAIL+1)); fi
# R5 queue.db integrity + cq counts
INT="$(sqlite3 /root/cios/queue/queue.db 'PRAGMA integrity_check;' 2>/dev/null || echo ERROR)"
if [ "$INT" = "ok" ]; then echo "R5 queue-db-integrity: PASS"; else echo "R5 queue-db-integrity: FAIL ($INT)"; VFAIL=$((VFAIL+1)); fi
if /root/cios/bin/cq counts >/tmp/cq-counts.txt 2>&1; then echo "R5 cq-counts: PASS ($(head -c 200 /tmp/cq-counts.txt | tr '\n' ' '))"; else echo "R5 cq-counts: FAIL (cq counts exited non-zero)"; VFAIL=$((VFAIL+1)); fi
# R6 models present with exact sizes
S3B="$(stat -c %s /root/cios/models/qwen2.5-coder-3b-instruct-q4_k_m.gguf 2>/dev/null || echo "")"
S7B="$(stat -c %s /root/cios/models/qwen2.5-coder-7b-instruct-q4_k_m.gguf 2>/dev/null || echo "")"
if [ "$S3B" = "2104932800" ] && [ "$S7B" = "4683073536" ]; then
  echo "R6 models: PASS (3B=$S3B 7B=$S7B)"
else
  echo "R6 models: FAIL (3B=$S3B want 2104932800; 7B=$S7B want 4683073536)"; VFAIL=$((VFAIL+1))
fi
# R7 crontab restored
if crontab -l 2>/dev/null | grep -q cios-dev-cycle; then echo "R7 crontab: PASS"; else echo "R7 crontab: FAIL (cios-dev-cycle missing)"; VFAIL=$((VFAIL+1)); fi
# R8 services enabled
EN=""
for s in gitea.service krakenbot-paper.service cios-agent.service; do
  systemctl is-enabled "$s" 2>/dev/null | grep -q enabled || EN="$EN $s"
done
if [ -z "$EN" ]; then echo "R8 services-enabled: PASS"; else echo "R8 services-enabled: FAIL (not enabled:$EN)"; VFAIL=$((VFAIL+1)); fi
# Extra: service is-active states (informational — a real restore with secrets
# should show them active; in test mode they may be degraded for key reasons).
for s in gitea.service krakenbot-paper.service cios-agent.service; do
  echo "service $s is-active=$(systemctl is-active "$s" 2>/dev/null)"
done
echo "user timers: $(systemctl --user list-timers --all 2>/dev/null | grep -c 'cios-' || true) cios timers listed"
if [ "$VFAIL" = "0" ]; then echo "VERIFICATION: all R4-R8 checks PASS"; else echo "VERIFICATION: $VFAIL of 6 check group(s) FAILED — see above; fix before trusting this restore"; fi
echo "=== post-restore notes ==="
echo "1. Update Gitea's ROOT_URL in /etc/gitea/app.ini to this host's new public IP"
echo "   (it still says the old server's IP) and restart gitea.service."
echo "2. Check the WireGuard mesh: wg show (peer EC2 10.8.0.2 should show a"
echo "   recent handshake). No EC2-side change is needed — Ubuntu initiates"
echo "   to EC2's stable IP and EC2 learns the new source IP automatically."
echo "3. Check the Telegram digest at the next hour."
echo "4. The daily backup timer (cios-daily-server-backup.timer) resumes on"
echo "   its own schedule — confirm with: systemctl --user list-timers"
echo "5. If a Drive remote's token is expired (ciosskynet1 already is), that"
echo "   remote cannot be written to until it is re-authorized (browser OAuth)."
echo "   The daily backup uses gdrive (main account), which is the working one."
echo "RESTORE DONE"
