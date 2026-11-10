# Telemetry log format — Conscious Intelligence Operating System (CIOS)

Status: records the Conscious Intelligence Operating System (CIOS) **0.99.0** actually keeps. The only persisted log is the journal text file. Sample rings stay in memory. The learn file stores three weights, not a sample log.

## Journal file (the log)

`journal_flush` writes oldest-first text to `var/log/cios.log`. If that write fails, it tries `cios.log`. `journal_load` reads the same paths, at most 2047 bytes.

Each stored line is:

```text
TAG message\n
```

`TAG` is three characters and one space:

| Tag | `enum jrnl_level` | Value |
|-----|-------------------|-------|
| `INF` | `JRN_INFO` | 0 |
| `WRN` | `JRN_WARN` | 1 |
| `ERR` | `JRN_ERR` | 2 |
| `DBG` | `JRN_DBG` | 3 |

The message is truncated to 79 characters (`JRN_LINE` is 80, including the NUL in memory). The in-memory ring holds 64 entries (`JRN_MAX`). `journal_get(0)` is the newest entry. The file is the other order: oldest first.

`journal_load` parses a line as a tagged record only when the fourth character is a space. The level is then the first character: `W`, `E`, `D`, or anything else for info. It then skips four characters and takes the rest of the line. Lines that do not match are stored as info with the raw text. There is no timestamp, no pid, and no sequence number in the file.

## In-memory observe ring (not a file)

`kernel/include/observe.h`:

```c
struct obs_event {
    uint32_t kind;
    uint32_t code;   /* syscall number or a status */
    uint32_t a0;
    uint32_t pid;
    uint64_t ticks;
};
```

Kinds: `OBS_KIND_SYSCALL` 1, `OBS_KIND_PROC` 2, `OBS_KIND_EVOLVE` 3, `OBS_KIND_POLICY` 4. The ring length is 32. `observe_get(0)` is the newest. `syscall_dispatch` posts a syscall event except for `SYS_YIELD`, `SYS_GETTICKS`, and `SYS_POLL_IN`. Nothing in this tree writes `obs_event` to disk.

## In-memory telemetry samples (not a file)

`kernel/include/learn.h`:

```c
struct telem_sample {
    uint32_t ticks;
    uint32_t mem_free_pages;
    uint32_t mem_total_pages;
    uint32_t observe_n;
    uint32_t journal_n;
    uint32_t syscall_hint;
};
```

`learn_sample` keeps 32 of these in a ring. `syscall_hint` is the count of syscalls since the previous sample, then the counter resets. `learn_last()` returns the latest sample. `learn_export` does not write the ring.

Weights updated from those samples are three integers in `0..100`: memory pressure, activity, and stability (`w_mem`, `w_act`, `w_stb`). They start at 50. The EMA coefficients in `learn_update` are 20, 25, and 15. Scheduler and agent hints are derived from the weights (`learn_hint_sched`, `learn_hint_agent`). The hint values are kernel return codes, not log records.

## Learn weight blob (not a sample log)

`learn_export` writes the native memory image of `struct learn_blob` to `var/lib/learn.weights` (or a path argument) and calls `diskfs_sync`:

| Field | Type | Value on export |
|-------|------|-----------------|
| `magic` | `uint32_t` | `0x4C524E31` (`LRN1`) |
| `version` | `uint32_t` | `1` |
| `w_mem`, `w_act`, `w_stb` | `uint32_t` | Weights, clamped to 0..100 on import |
| `samples` | `uint32_t` | How many ring slots have been filled (not the samples themselves) |
| `reserved[4]` | `uint32_t` | Zero |

The struct is all `uint32_t` fields and is not marked `packed`. On the little-endian 64-bit targets this tree builds, that is 40 bytes with no padding. `learn_import` rejects a short read, a bad magic, or `version != 1`. It restores the three weights only. It does not restore samples. Multi-byte fields are host endianness of the kernel that wrote the file.

## Not specified in 0.99.0

- A file or packet that dumps `obs_event` or `telem_sample` records.
- Timestamps other than the raw tick count inside the in-memory structs.
- A journal version header, checksum, or rotation rule.
- Whether `var/log/cios.log` is append-only. `journal_flush` replaces the blob via `vfs_write` of the current ring.
- A stable size for `struct learn_blob` on a platform whose `uint32_t` alignment differs. This tree does not define one.
- An external telemetry schema (no JSON, no protobuf, no syslog framing). The text journal and the 40-byte weight image are the persisted forms.
