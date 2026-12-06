# Interface: Recon scanner → SEAL/CIOS journal (job #2615)

This note fixes how Recon scan results are written to the CIOS journal.
It is checked against the code on `main`:

- `recon.py`: `parse_northwater_lab(path) -> list[tuple[str, int]]`
- `contrib/seal/cios_journal.py`: the SEAL/host model of the journal
- `kernel/journal.c` and `kernel/include/journal.h`: the kernel ring

Lab-only and offline: Recon reads pre-generated `.northwater.lab` files and
does no network I/O. Nothing here touches keys, wallets or live systems.

## 1. What the journal accepts (source facts)

| Fact | Value | Where |
| --- | --- | --- |
| Ring size | `JRN_MAX 64` entries; the oldest is overwritten | `kernel/include/journal.h`, `Journal.log` |
| Line buffer | `JRN_LINE 80`, so at most **79** message chars (`JRN_MSG_MAX = 79`) | `journal.h`, `clip_message` |
| Stored line | `TAG message\n`, with TAG one of `INF`, `WRN`, `ERR`, `DBG` | `format_line`, `journal_flush` |
| Level on load | taken from the first byte (`W`, `E`, `D`, else info), only if byte 4 is a space | `parse_records` |
| Load budget | `journal_load` reads only the first **2047** bytes (`LOAD_MAX`) | `cios_journal._prefix` |
| Flush size | up to `JRN_MAX * (JRN_LINE + 8)` bytes to `var/log/cios.log` | `journal_flush` |
| Empty message | `INF ` with no text is dropped on load | `parse_records` |
| NUL | the message stops at the first NUL | `clip_message` |

**Finding (budget mismatch):** a full flush can be about 5.6 KB, but load
keeps only the first 2047 bytes, which are the **oldest** lines. After a
reboot the newest Recon lines are the ones lost. Recon must keep its output
small (section 3) until the loader is changed to keep the tail.

## 2. Line format

Recon writes one journal line per finding, then one summary line:

```
recon <ip>:<port> <code>[ <detail>]
recon scan <file-stem> hosts=<n> high=<h> med=<m>
```

- `<ip>` is dotted IPv4 (≤ 15 chars) and `<port>` is 1–65535 (≤ 5 chars).
  So `recon ` + host + space uses at most 28 chars, which leaves **51 chars**
  for `<code>[ <detail>]`. The writer clips to 79, so an over-long detail
  is cut and never wraps into a second record.
- Only printable ASCII, with no NUL, CR or LF. A newline would split one
  finding into two records on load.
- `<code>` is a fixed token, so tools can grep it:

| Code | Meaning | Journal level |
| --- | --- | --- |
| `open` | a parsed host:port (only with `--verbose`) | `DBG` |
| `risky-service` | a port in the risky-service table (e.g. 23 telnet) | `WRN` |
| `duplicate` | the same host:port listed twice | `WRN` |
| `invalid-ip` / `invalid-port` | a malformed entry | `WRN` |
| `out-of-scope` | not private, loopback, link-local or documentation space | `ERR` |
| summary (`recon scan …`) | always written last | `INF`, or `ERR` if `high>0` |

Severity mapping: high → `ERR`, medium → `WRN`, info → `INF`,
trace → `DBG`. The codes match the `analyze()` rules proposed in #2558;
until that lands, Recon on `main` only parses, so only `open` and the
summary can be produced.

## 3. Budget rules

1. Write at most **16** finding lines per scan, keeping the highest
   severity first, then the summary. A scan therefore uses at most 17 of
   the 64 ring slots and cannot evict a whole boot's history.
2. With at most 79 + 5 bytes per stored line, 17 lines are at most
   1428 bytes, which fits the 2047-byte load budget on its own.
3. If more than 16 findings exist, the summary carries the true counts.
   The full list goes to a lab file next to the input, never to the
   journal.

## 4. Example (canonical)

```
WRN recon 10.0.0.5:23 risky-service telnet
WRN recon 10.0.0.5:23 duplicate
ERR recon 8.8.8.8:53 out-of-scope
ERR recon scan northwater hosts=3 high=1 med=2
```

This blob passes `cios_journal.is_canonical()`: loading and then flushing
it gives back the same bytes. `tests/recon-journal-doc.sh` checks this, the
79-char limit, and the source facts in section 1.

## 5. Open items

- Loader keeps the oldest 2047 bytes (see the finding in section 1). A fix
  would read the last 2047 bytes, or flush less.
- A Recon writer (`recon.py journal FILE`) would use `cios_journal.format_line`
  so the host and kernel formats stay identical; it is not implemented here.
