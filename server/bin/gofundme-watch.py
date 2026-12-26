#!/usr/bin/env python3
"""GoFundMe donation watcher: checks Gmail via IMAP, alerts via Telegram.

Credentials: ~/.config/cios/gmail.env (mode 600):
  GMAIL_USER=you@gmail.com
  GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx   (Gmail app password, 16 chars)
Seen UIDs: ~/cios/state/gofundme-watch/seen.json
Alerts: ~/cios/bin/tg-notify --kind alert
Exits silently (0) when not configured. Never logs credentials.
First run baselines: existing GoFundMe mail is recorded as seen WITHOUT
alerting, so only donations arriving after setup trigger an alert.
"""
import email
import imaplib
import json
import os
import re
import subprocess
import sys
from email.header import decode_header

HOME = os.path.expanduser("~")
CFG = os.path.join(HOME, ".config/cios/gmail.env")
STATE_DIR = os.path.join(HOME, "cios/state/gofundme-watch")
STATE_FILE = os.path.join(STATE_DIR, "seen.json")
TG_NOTIFY = os.path.join(HOME, "cios/bin/tg-notify")


def load_cfg():
    if not os.path.exists(CFG):
        return None
    d = {}
    for line in open(CFG):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def decode_hdr(h):
    if not h:
        return ""
    out = ""
    for b, enc in decode_header(h):
        if isinstance(b, bytes):
            out += b.decode(enc or "utf-8", errors="replace")
        else:
            out += b
    return out


def body_text(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try:
                    return part.get_payload(decode=True).decode("utf-8", errors="replace")
                except Exception:
                    continue
        return ""
    try:
        return msg.get_payload(decode=True).decode("utf-8", errors="replace")
    except Exception:
        return ""


def main():
    cfg = load_cfg()
    if not cfg or not cfg.get("GMAIL_USER") or not cfg.get("GMAIL_APP_PASSWORD"):
        return 0  # not configured yet; stay silent
    os.makedirs(STATE_DIR, exist_ok=True)
    first_run = not os.path.exists(STATE_FILE)
    seen = set()
    if not first_run:
        try:
            seen = set(json.load(open(STATE_FILE)))
        except Exception:
            seen = set()
    m = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    m.login(cfg["GMAIL_USER"], cfg["GMAIL_APP_PASSWORD"])
    m.select("INBOX")
    uids = set()
    for crit in ('(FROM "gofundme")', '(SUBJECT "GoFundMe")'):
        typ, data = m.search(None, crit)
        if typ == "OK" and data and data[0]:
            uids.update(data[0].split())
    alerts = []
    for uid in sorted(uids):
        u = uid.decode()
        if u in seen:
            continue
        if first_run:
            seen.add(u)  # baseline only; no alert for pre-existing mail
            continue
        typ, msg_data = m.fetch(uid, "(RFC822)")
        if typ != "OK" or not msg_data or not msg_data[0]:
            seen.add(u)
            continue
        msg = email.message_from_bytes(msg_data[0][1])
        subj = decode_hdr(msg.get("Subject", ""))
        text = (subj + "\n" + body_text(msg)[:3000]).lower()
        if "donat" not in text:
            seen.add(u)
            continue
        amt = re.search(r"\$[\d,]+(?:\.\d{2})?", subj + " " + body_text(msg)[:500])
        alerts.append((u, subj, amt.group(0) if amt else ""))
        seen.add(u)
    m.close()
    m.logout()
    for u, subj, amt in alerts:
        text = "GoFundMe donation%s: %s" % ((" (" + amt + ")") if amt else "", subj)
        try:
            subprocess.run([TG_NOTIFY, "--kind", "alert", "--dedupe", "gofundme-" + u, text],
                           timeout=30, check=False)
        except Exception:
            pass
    json.dump(sorted(seen)[-500:], open(STATE_FILE, "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
