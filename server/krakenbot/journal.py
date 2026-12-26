"""Append-only JSONL journal, with a memory-safe tail helper.

Rotates the live file in place when it exceeds ROTATE_BYTES (100 MiB).
The rotated file is left next to the live journal as journal-<UTC>.jsonl;
~/cios/bin/krakenbot-journal-rotate.sh later gzip-archives those files
into ~/cios/backups. Rotation never deletes data and never raises into
the caller: a failed rotate just keeps appending to the current file.
"""

from pathlib import Path
import json
import os
import time

ROTATE_BYTES = 100 * 1024 * 1024


class Journal:
    def __init__(self, p="data/journal.jsonl"):
        self.p = Path(p)
        self.p.parent.mkdir(parents=True, exist_ok=True)

    def _maybe_rotate(self):
        try:
            if not self.p.exists() or self.p.stat().st_size < ROTATE_BYTES:
                return
            ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
            dest = self.p.with_name("journal-%s.jsonl" % ts)
            n = 1
            while dest.exists():
                dest = self.p.with_name("journal-%s-%d.jsonl" % (ts, n))
                n += 1
            os.rename(self.p, dest)
        except OSError:
            return

    def event(self, name, **kw):
        self._maybe_rotate()
        payload = {"ts": time.time(), "event": name}
        payload.update(kw)
        with self.p.open("a") as f:
            f.write(json.dumps(payload) + "\n")

    def tail_text(self, max_bytes=12000):
        """Return the last max_bytes of the file without loading the whole journal."""
        if not self.p.exists():
            return "No journal yet."
        size = self.p.stat().st_size
        with self.p.open("rb") as f:
            if size > max_bytes:
                f.seek(size - max_bytes)
                data = f.read()
                # Drop a possible torn first line.
                nl = data.find(b"\n")
                if nl >= 0:
                    data = data[nl + 1 :]
            else:
                data = f.read()
        return data.decode("utf-8", errors="replace")
