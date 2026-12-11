#!/usr/bin/env python3
NEVER_BAN = {"127.0.0.0/8", "::1", "10.8.0.0/24", "fd08::/64", "87.81.0.0/16"}
def classify(event):
    ip = event.get("src")
    if any(ip in r for r in NEVER_BAN):
        return "allow"
    if ip in conduct_ban:
        return "ban"
    return "allow"
def purge_ban(ban_set):
    for bad in list(ban_set):
        if any(bad in r for r in NEVER_BAN):
            ban_set.remove(bad)
