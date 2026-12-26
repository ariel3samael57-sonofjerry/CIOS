# cios-agent

Always-on Telegram assistant-admin for @cios_ec2_bot.

- Only Ariel (Telegram user ID in the source) can talk to it or tap Approve.
- Read-only status runs immediately. Root/state-changing commands are shown verbatim and need an Approve tap.
- Hard holds cannot be lifted from Telegram.
- Writer hook for reports and X drafts uses the existing local Qwen2.5-1.5B Instruct Q4_K_M. One request at a time, nice 15, 1 thread, skipped if the queue worker is busy. No model downloads.
- This process is the single getUpdates poller. Do not run cios-telegram-chat at the same time.

Usage:
  cios-agent --dry-run
  cios-agent --post-tests
  cios-agent                 # long-poll loop
  python3 test-cios-agent.py
