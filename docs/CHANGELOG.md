# CIOS changelog

Rebuilt from the `RELEASE.txt` shipped inside each `CIOS-kernel-<ver>.zip` on Google Drive (0.43.0 through 0.99.0, 57 releases). Each section is that release's note, verbatim. Releases before 0.43.0 were published as AIOS and are not on Drive as source zips.

## 0.99.0

```
CIOS 0.99.0 — Phase BC: bin/uniq + httpserv ?uniq=

bin/uniq <file> — collapses consecutive duplicate lines
bin/httpserv: ?uniq=name returns unique consecutive lines
```

## 0.98.0

```
CIOS 0.98.0 — Phase BB: bin/sort + httpserv ?sort=

bin/sort <file> — prints lines in sorted order (up to 32)
bin/httpserv: ?sort=name returns sorted lines of the file
```

## 0.97.0

```
CIOS 0.97.0 — Phase BA: bin/tail + httpserv ?tail=

bin/tail <file> [n] — prints last n lines (default 10)
bin/httpserv: ?tail=name returns last 5 lines of the file
```

## 0.96.0

```
CIOS 0.96.0 — Phase AZ: bin/head + httpserv ?head=

bin/head <file> [n] — prints first n lines (default 10)
bin/httpserv: ?head=name returns first 5 lines of the file
```

## 0.95.0

```
CIOS 0.95.0 — Phase AY: bin/wc + httpserv ?stat=

bin/wc <file> — prints lines words bytes filename
bin/httpserv: ?stat=name returns type=file size=N or type=missing
```

## 0.94.0

```
CIOS 0.94.0 — Phase AX: bin/grep + httpserv ?find=

bin/grep <pat> <file> — prints matching lines
bin/httpserv: ?find=pat searches README.md and returns matches
```

## 0.93.0

```
CIOS 0.93.0 — Phase AW: bin/echo + httpserv ?rm=

bin/echo [args] [>file] — prints or writes arguments
bin/httpserv: ?rm=name unlinks and returns removed/error
```

## 0.92.0

```
CIOS 0.92.0 — Phase AV: bin/mv + httpserv status lines

bin/mv <src> <dst> — copy then unlink
bin/httpserv appends created/written/error when create or put is used
```

## 0.91.0

```
CIOS 0.91.0 — Phase AU: bin/cp + httpserv body write

bin/cp <src> <dst> — copies file content via read + write_path
bin/httpserv: ?put=name with body after blank line writes the content
```

## 0.90.0

```
CIOS 0.90.0 — Phase AT: bin/rm, bin/touch, httpserv create

vfs_unlink + SYS_UNLINK (47) + SYS_WRITE_PATH (48)
bin/rm and bin/touch
bin/httpserv: ?create=name creates an empty file
```

## 0.89.0

```
CIOS 0.89.0 — Phase AS: bin/mkdir, bin/cat, richer HTTP headers

SYS_MKDIR (46)
bin/mkdir and bin/cat use the process cwd
bin/httpserv includes X-Path header with the requested path
```

## 0.88.0

```
CIOS 0.88.0 — Phase AR: relative paths + consistent process cwd

vfs_resolve already collapses . and .. and multi-segment paths
SYS_CHDIR / SYS_GETCWD now go through proc_chdir / proc_getcwd
Userspace tools and the shell share the same cwd view
cd .. and cd sub/dir work when the directories exist
```

## 0.87.0

```
CIOS 0.87.0 — Phase AQ: shell cd builtin + httpserv cwd restore

Shell cd prints the new directory on success
bin/httpserv saves cwd before ?dir= chdir and restores after each request
```

## 0.86.0

```
CIOS 0.86.0 — Phase AP: bin/cd + httpserv ?dir=

bin/cd [path] — chdir or print cwd
bin/httpserv looks for ?dir= in the request and chdirs before listing
```

## 0.85.0

```
CIOS 0.85.0 — Phase AO: chdir / getcwd

SYS_CHDIR (44) / SYS_GETCWD (45)
bin/ls prints cwd and can take an optional directory argument
Shell: exec bin/ls bin
```

## 0.84.0

```
CIOS 0.84.0 — Phase AN: SYS_VFS_LIST + bin/ls

SYS_VFS_LIST (43) copies vfs_list into user buffer
bin/ls — userspace tool that calls it
bin/httpserv /file and /ls now use the real syscall
```

## 0.83.0

```
CIOS 0.83.0 — Phase AM: filewatch + directory listing

bin/filewatch — creates eventfd, polls, prints on damage
bin/httpserv — /file or /ls returns a short directory listing
```

## 0.82.0

```
CIOS 0.82.0 — Phase AL: multi-subscriber eventfd + static file HTTP

eventfd uses sequence number; each process fd tracks last-seen
Multiple clients can wait on damage independently
bin/httpserv: /file/<vfs-path> serves VFS content; /ver /pid still work
```

## 0.81.0

```
CIOS 0.81.0 — Phase AK: pollable eventfd + HTTP path parser

FD_KIND_EVENT — eventfd is a real process fd
SYS_EVENTFD_CREATE returns a pollable fd
Compositor polls the eventfd directly
bin/httpserv parses GET path (/ver, /pid, default)
```

## 0.80.0

```
CIOS 0.80.0 — Phase AJ: eventfd + tiny HTTP server

eventfd_signal on damage_post
SYS_EVENTFD_READ / SYS_EVENTFD_PENDING
Compositor checks eventfd after short poll
bin/httpserv — listen/accept, serves plain-text 200
```

## 0.79.0

```
CIOS 0.79.0 — Phase AI: multi-socket echo server

sock_listen / sock_accept + SYS_LISTEN / SYS_ACCEPT
bin/echod — poll-based multi-client echo on port 7
Uses select/poll for accept + client reads
```

## 0.78.0

```
CIOS 0.78.0 — Phase AH: poll in compositor + select helper

Compositor waits via SYS_POLL (short timeout) instead of pure yield
userland/libc.h: select_read() wrapper over poll
Banner updated to Phase AH
```

## 0.77.0

```
CIOS 0.77.0 — Phase AG: poll syscall + timeout nc

SYS_POLL (37) — multi-fd poll with timeout ticks
Covers pipes, files, sockets, console
bin/nc uses poll with 200-tick timeout after send
```

## 0.76.0

```
CIOS 0.76.0 — Phase AF: argv on exec + non-blocking sockets

proc_exec_args(path, args) builds multi-word argv on user stack
Shell: exec bin/nc 10.0.2.2 80
bin/nc parses IP/port/message from argv
O_NONBLOCK on socket fds returns EAGAIN from read when no data
```

## 0.75.0

```
CIOS 0.75.0 — Phase AE: Sockets in per-process fd table

SYS_SOCKET returns a process fd
fd_read / fd_write / fd_close dispatch to sock_* for FD_KIND_SOCKET
bin/nc uses normal read/write/close after connect
```

## 0.74.0

```
CIOS 0.74.0 — Phase AD: Userspace socket syscalls + bin/nc

SYS_SOCKET / CONNECT / SEND / RECV / SOCKCLOSE
bin/nc userspace HTTP client (hard-coded 10.0.2.2:80)
Shell still has kernel httpget; userspace path available via exec bin/nc
```

## 0.73.0

```
CIOS 0.73.0 — Phase AC: SHM guihello + HTTP/nc client
```

## 0.72.0

```
CIOS 0.72.0 — Phase AB: SHM syscalls + compositor blit + TCP echo

SYS_SHM_CREATE/ATTACH/WRITE/BLIT
Compositor blits win0/win1 SHM regions
Shell: accept, tcpecho
```

## 0.71.0

```
CIOS 0.71.0 — Phase AA: SHM client buffers + TCP listen/accept

shm_create/attach/write/read/blit (4KB regions)
tcp_listen + tcp_accept (passive open)
Shell: shm, shmtest, listen [port]
```

## 0.70.0

```
CIOS 0.70.0 — Phase Z: Product polish

docs/INSTALL.md, docs/ACCESSIBILITY.md, README refresh
tests/ci-matrix.sh QEMU smoke
install command (AIFS seed)
a11y high-contrast palette
```

## 0.69.0

```
CIOS 0.69.0 — Phase Y: Multi-user & security

UID/GID on processes; inherit on fork
Capabilities: ADMIN EVOLVE NET KILL RAWIO
Secure evolve: CAP_EVOLVE + signed MAC trailer
Shell: id, su, cap, secure on|off
```

## 0.68.0

```
CIOS 0.68.0 — Phase X: Learned weight blobs + policy guardrails

learn_export / learn_import (var/lib/learn.weights, magic LRN1)
learn_hint_agent policy-gated (enforce ⇒ no aggressive; kill-deny ⇒ idle)
Shell: export [path], import [path]
```

## 0.67.0

```
CIOS 0.67.0 — Phase W: Durable journal, service units, recovery

journal_flush / journal_load → var/log/cios.log + diskfs_sync
etc/svc/*.unit + service_load_units / apply_units
recover_boot / recover_mark_clean (var/run/boot.ok)
Shell: flush, sync, recover, clean
```

## 0.66.0

```
CIOS 0.66.0 — Phase V: TCP subset + BSD sockets

TCP: SYN, SYN-ACK, ESTABLISHED, send/recv/close (minimal PCB)
socket(AF_INET, SOCK_STREAM|DGRAM), bind, connect, send, recv, close
Shell: tcp, socktest
```

## 0.65.0

```
CIOS 0.65.0 — Phase U: Userspace display server

display_claim/release/query syscalls
Exclusive FB ownership (kernel vs userspace)
SYS_FB_FILL/TEXT gated by display_may_draw
Boot: compositor first as display server
Shell: display
```

## 0.64.0

```
CIOS 0.64.0 — Phase T: Telemetry & Adaptive Learning

See docs/ROADMAP-PRODUCTION.md
learn_sample/update, EMA weights, sched/agent hints
Shell: telemetry, learn, adapt
```

## 0.63.0

```
CIOS 0.63.0 — Phase S: Services & Journal

S1 Journal ring (64 lines)
S2 Service table start/stop/status
S3 Boot defaults: journald, observe, policy
S4 Shell: journal, svc
```

## 0.62.0

```
CIOS 0.62.0 — Phase R: Conscious control plane

R1 Evolve buttons: Commit / Status on Control window
R2 Policy UI: PolOn / PolOff / DenyKill buttons
R3 Observe stream: live last events in Control window
R4 Agent: agent_tick() propose→policy→observe; shell `agent`

Control window (was About) — click buttons with mouse.
```

## 0.61.0

```
CIOS 0.61.0 — Phase Q5: Per-process fd tables

- tables[PROC][FD_MAX] instead of one global table
- ftab() selects table for current pid
- fd_clone_from(parent, child) on fork (share pipes, bump refcounts)
- Shell: fdtest

Phase Q extended: Q1–Q5.
```

## 0.60.0

```
CIOS 0.60.0 — Phase Q4: Userspace init

bin/init execs bin/compositor; boot prefers init→compositor→kernel GUI.
```

## 0.59.0

```
CIOS 0.59.0 — Phase Q start (Q1–Q3 foundations)

Q1 Pipelines:
  shell: left | right  (echo, version, ls, cat) | (cat, more, wc, grep PAT)
  Uses fd_pipe + write left into pipe + read right

Q2 Nonblocking / poll:
  FD_O_NONBLOCK, fd_set_flags / fd_get_flags
  fd_poll(fd, want_read, want_write)
  Pipe read/write return -2 (EAGAIN) when nonblocking would block
  Shell: polltest

Q3 Per-process cwd:
  struct proc.cwd[]; proc_chdir / proc_getcwd
  fork copies cwd; cd/pwd use process cwd (synced with VFS)

Q4 (next): userspace init launching compositor
```

## 0.58.0

```
CIOS 0.58.0 — Phase P4: Multi-client damage

Kernel:
  damage_post_client(client, x,y,w,h)
  Ring tracks per-client post counts
  SYS_DAMAGE_POST a2 = client id
  damage_report shows clients[]

Userspace compositor:
  Simulates client 1 + client 2 damage posts
  Polls ring and marks per-client hit regions
  Tokyo Night dual-window layout

Shell:
  damagetest — posts from clients 1,2,3 and reports
```

## 0.57.0

```
CIOS 0.57.0 — Phase P3: Pipe wait queues

- proc_sleep(chan) / proc_wakeup(chan) on process table
- struct proc.wchan for sleep channel
- Pipe read: sleep while empty & writers remain; wakeup writers after read
- Pipe write: sleep while full & readers remain; wakeup readers after write
- fd_close: drop reader/writer counts and wakeup channel
- Single-runner safety: if no other runnable proc, yield once instead of hang

pipetest exercises buffer path; multi-proc consumers use true sleep/wake.
```

## 0.56.0

```
CIOS 0.56.0 — Phase P2: Copy-on-write fork

- PTE_COW software bit (1<<9)
- vmm_clone_user_as: share user pages R/O+COW (no eager copy)
- Parent PTEs also marked COW when possible
- vmm_cow_fault: on write #PF, alloc+copy, map W for faulting AS
- Page-fault stub returns via iretq when handled
- Shell: cowtest / forktest updated

Next: P3 pipe wait queues, P4 multi-client damage
```

## 0.55.0

```
CIOS 0.55.0 — Phase P1b: Desktop stays alive after splash

- Skip shell_port_demo (fork/evolve stress) before auto-GUI — it left bad state
- Accept cios.gui=0 and aios.gui=0
- Harden PS/2 init (bounded drains, tolerate missing aux)
- GUI breadcrumbs; null-safe window titles
- FB mapping from 0.54 retained
```

## 0.54.0

```
CIOS 0.54.0 — Phase P1: Framebuffer mapping fix

- map_fb_range installs PDPT entries for GB 0..3 (covers QEMU FB @ 0xFD000000)
- Private aligned PDs per GB; 2MiB PS pages with P+W
- Null-safe fb_clear/fill/pixel
- Logs mapped phys/size after fb_map
- Restores live GUI under QEMU std VGA + Multiboot2 FB tag
```

## 0.53.0

```
CIOS 0.53.0 — Phase O: Observation, policy, desktop evolve

Observation ring (observe.c):
  32 events: syscall / proc / evolve / policy
  observe_post / observe_get / observe_report
  Shell: observe

Syscall policy (policy.c):
  Deny-list + enforce on/off
  policy_check() at syscall entry
  Denied calls return -1 and log policy events
  Shell: policy | policy deny <n> | policy allow <n> | on/off

Desktop:
  About window → Evolve/Observe panel (event ring summary)

Evolve:
  stage posts OBS_KIND_EVOLVE events
```

## 0.52.0

```
CIOS 0.52.0 — Phase N4: Bootloader loads staged slot images

Boot layout (ISO):
  /boot/slot_a.img   Multiboot2 kernel for slot A (from aios-kernel-a.elf)
  /boot/slot_b.img   Multiboot2 kernel for slot B (from aios-kernel-b.elf)
  /boot/active_slot  Preference marker ("A" or "B")
  /boot/aios-kernel*.elf  Legacy paths kept

GRUB:
  Default entry multiboot2 /boot/slot_a.img
  Explicit slot A / slot B image entries
  Legacy kernel.elf entry retained

Evolve:
  EVOLVE_IMG_A/B = boot/slot_a.img / boot/slot_b.img
  evolve stage also vfs_put_blob() to the inactive slot image path
  commit writes boot/active_slot preference

Phase N complete (N1–N4).
```

## 0.51.0

```
CIOS 0.51.0 — Phase N3: Hierarchical directories

VFS:
  - Absolute paths stored without leading '/'
  - vfs_resolve() with . / .. and cwd
  - vfs_mkdir / vfs_chdir / vfs_getcwd
  - vfs_list_cwd() lists one directory level (dirs show trailing /)
  - Seed dirs: bin/, home/

Shell:
  mkdir <path>   create directory
  cd [path]      change directory (/ = root)
  pwd            print cwd
  ls             list current directory only

diskfs_mkdir persists via vfs_mkdir + sync when mounted.
```

## 0.50.0

```
CIOS 0.50.0 — Phase N2: Pipes + blocking I/O

- fd kinds: console / file / pipe_r / pipe_w
- Ring buffer pipes (4 pipes × 512 bytes)
- fd_pipe(), blocking read (empty+writers) and write (full+readers) via yield
- EOF when writers close; EPIPE-style when no readers
- SYS_PIPE (24): returns (wfd<<32)|rfd
- Shell: pipetest

Next: N3 hierarchical AIFS, N4 slot images
```

## 0.49.0

```
CIOS 0.49.0 — Phase M5: Compositor damage IPC

Kernel:
  SYS_DAMAGE_POST (22) / SYS_DAMAGE_POLL (23)
  damage ring (16 rects), damage_report(), shell: damage
  SYS_FB_FLUSH posts full-screen or explicit damage

Userspace compositor:
  Self-test client posts damage each ~1s
  Polls queue and shows last damage rect
  bin/compositor updated ELF blob

Phase M complete (M1–M5). Phase N: N2 pipes next.
```

## 0.48.0

```
CIOS 0.48.0 — Phase M4: Net RX polish

- virtio-net-pci: volatile rings, RX nudge + spin before empty
- ARP: seed QEMU SLIRP gateway 10.0.2.2 (52:55:0a:00:02:02)
- ARP resolve: longer drain / more retries
- DHCP: longer wait windows, hostname CIOS
- net_poll_stack(): drain + ARP demux helper

Ping gateway should resolve via seeded cache even when DHCP OFFER is late.
```

## 0.47.0

```
CIOS 0.47.0 — Phase M3: Interactive Calculator

Calculator app:
  - Display + 4x4 keypad (mouse click)
  - Ops: + - * / =  Clear (C)
  - Keyboard when focused (digits, Enter=)
  - Integer arithmetic; div-by-zero → Err

Phase M: M1 Terminal, M2 Files preview, M3 Calculator done
Next: M4 Net RX or N2 pipes
```

## 0.46.0

```
CIOS 0.46.0 — Phase M2: Files preview

Files app:
  - Split view: name list | preview pane
  - Click a file name to select (highlight) and preview
  - vfs_read text into preview (printable chars)
  - Binary/missing shows warning line

Phase M: M1 Terminal done, M2 preview done; next M3 Calc / M4 Net RX
Phase N: N1 private AS done
```

## 0.45.0

```
CIOS 0.45.0 — Phase N1: Private user address spaces on fork

- vmm_map_user_page(cr3, ...) maps into a specific CR3 (private tables)
- vmm_clone_user_as(parent): new PML4, copies USER_BASE..USER_LIMIT pages
  into freshly allocated frames (full page copy — COW later)
- proc_fork() assigns child a cloned CR3 instead of sharing parent->cr3
- forktest logs child address space pointer

Phase N next: N2 blocking I/O/pipes, N3 hierarchical AIFS, N4 slot images
```

## 0.44.0

```
CIOS 0.44.0 — Phase M1: Interactive Terminal

Desktop Terminal app (window 8 / key 8):
  - Line editor with US QWERTY + Shift
  - Backspace, Enter
  - Scrollback history (8 lines)
  - Built-ins: help, version, clear, uptime, ticks, ls, uname
  - Focus Terminal to type; Tab cycles windows; Q quits GUI

Phase M roadmap continues: M2 Files preview, M3 Calc, M4 Net RX, M5 IPC
```

## 0.43.0

```
CIOS 0.43.0 — Conscious Intelligence Operating System

Rename: AIOS → CIOS (Conscious Intelligence Operating System)

GUI apps 1 & 2 improved:
  Welcome — CIOS branding, multi-arch, full shortcut guide
  Files — live VFS browser with type prefixes and entry count

Cmdline: cios.slot=A|B, cios.gui=0 (aios.* still accepted)

Artifacts: CIOS-0.43.0-x86_64.iso + source zip
```
