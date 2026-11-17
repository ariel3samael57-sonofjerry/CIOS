"""CIOS full-OS roadmap: milestones in dependency order, grounded in the repo
at 3e20c8a (CIOS 0.99.0). Each M/L/XL job lists its S units; Skynet turns
those into an ordered chain of S jobs. Unit types: doc, vectors, header,
func, test, wire, port. hard=True means even the S piece needs the large tier.
"""

def U(t, name, target="", hard=False, detail="", context=None):
    d = {"type": t, "name": name, "target": target, "hard": hard, "detail": detail}
    if context: d["context"] = context
    return d

MILESTONES = [
 {"key": "M0", "name": "Harden and test the existing kernel",
  "have": "27k lines of freestanding C in kernel/, 49 syscalls, host tests only for ENA descriptors (tests/ena-desc.sh) and Ed25519 update signatures (tests/update-sig.sh); tests/static-test.sh still greps the old AIOS banner.",
  "exit": "Every pure helper has a host unit test run in CI; host freestanding compile of every kernel source is a CI gate; parsers are fuzzed.",
  "jobs": [
   {"title": "Host unit test for ip_checksum (RFC 1071)", "size": "S", "min": "tiny", "kind": "test_vectors",
    "spec": {"target": "tests/ip-checksum.sh", "function": "ip_checksum", "source": "kernel/ipv4.c", "reference": "rfc1071",
             "detail": "Inputs are byte buffers; the result is the 16-bit one's-complement checksum as ip_checksum returns it."}},
   {"title": "Host test harness and CI gate", "size": "M", "units": [
     U("doc", "Host testing guide", "docs/os/TESTING.md", detail="How host-side tests in tests/ work: ena-desc.sh, update-sig.sh, ip-checksum.sh; how to add one."),
     U("wire", "make host-test target running every tests/*.sh that needs no QEMU", "Makefile"),
     U("wire", "host freestanding compile of every C_SRCS file as a script", "tests/host-compile.sh"),
     U("wire", "CI step running make host-test in the static job", ".github/workflows/build.yml")]},
   {"title": "Unit tests for kernel/vfs.c path resolution", "size": "M", "units": [
     U("doc", "VFS path rules", "docs/os/VFS.md", detail="How vfs_resolve normalises '.', '..', repeated slashes and relative paths against the cwd."),
     U("func", "split vfs_resolve into a pure helper usable on the host", "kernel/vfs.c"),
     U("test", "host test for vfs_resolve normalisation", "tests/vfs-resolve.c")]},
   {"title": "Unit tests for the portable physical frame allocator", "size": "M", "units": [
     U("func", "make pmm_portable bitmap helpers testable with an injected memory map", "kernel/pmm_portable.c"),
     U("test", "host test: alloc/free/double-free/exhaustion in pmm_portable", "tests/pmm-portable.c")]},
   {"title": "Fuzz the packet and file parsers on the host", "size": "L", "units": [
     U("func", "extract dhcp_parse into a host-buildable unit", "kernel/dhcp.c"),
     U("test", "libFuzzer-style harness for dhcp_parse run for 60s in CI", "tests/fuzz-dhcp.c"),
     U("func", "extract ELF header validation from kernel/elf.c", "kernel/elf.c"),
     U("test", "fuzz harness for ELF header validation", "tests/fuzz-elf.c"),
     U("test", "fuzz harness for tcp_handle segment parsing", "tests/fuzz-tcp.c", hard=True)]},
   {"title": "Kernel subsystem status page", "size": "S", "min": "tiny", "kind": "doc",
    "spec": {"target": "docs/os/STATUS.md", "detail": "One section per subsystem: memory, scheduler, syscalls, VFS/AIFS, network, drivers, GUI, update signing. Say what exists, not plans."}},
  ]},
 {"key": "M1", "name": "Memory management", "deps": ["M0"],
  "have": "pmm.c (141 lines) bitmap frames, vmm.c (401) 4-level paging, heap.c (151) a simple kernel heap.",
  "exit": "Per-process address spaces, demand paging, copy-on-write fork, slab kmalloc, mmap/munmap, guard pages.",
  "jobs": [
   {"title": "Slab allocator for kmalloc size classes", "size": "L", "units": [
     U("doc", "Slab allocator design", "docs/os/MEMORY.md"), U("header", "slab.h: kmem_cache API", "kernel/include/slab.h"),
     U("func", "kmem_cache_create", "kernel/slab.c"), U("func", "kmem_cache_alloc", "kernel/slab.c"), U("func", "kmem_cache_free", "kernel/slab.c"),
     U("test", "host test for slab alloc/free patterns", "tests/slab.c"), U("func", "route heap.c kmalloc through slab for <=2 KiB", "kernel/heap.c"),
     U("wire", "add slab.c to all three arch builds", "Makefile")]},
   {"title": "Page fault handler with demand paging", "size": "L", "units": [
     U("doc", "Fault handling and VMAs", "docs/os/MEMORY.md"), U("header", "vma.h: per-process VMA list", "kernel/include/vma.h"),
     U("func", "vma_insert / vma_find", "kernel/vma.c"), U("test", "host test for VMA list", "tests/vma.c"),
     U("func", "page fault handler maps zero pages for anonymous VMAs", "kernel/except.c", hard=True)]},
   {"title": "Copy-on-write fork", "size": "L", "units": [
     U("doc", "COW fork", "docs/os/MEMORY.md"), U("func", "frame reference counts in pmm", "kernel/pmm.c"),
     U("func", "mark user pages read-only + COW bit on fork", "kernel/vmm.c", hard=True), U("func", "COW break in the fault handler", "kernel/except.c", hard=True),
     U("test", "frame refcount host test", "tests/pmm-refcount.c")]},
   {"title": "mmap and munmap syscalls", "size": "M", "units": [
     U("doc", "mmap semantics", "docs/contracts/userland-abi.md"), U("func", "sys_mmap anonymous private", "kernel/syscall.c"),
     U("func", "sys_munmap", "kernel/syscall.c"), U("func", "libc mmap/munmap wrappers", "userland/libc.c")]},
   {"title": "Kernel stack guard pages", "size": "S", "min": "mid", "kind": "code",
    "spec": {"target": "kernel/vmm.c", "detail": "Leave an unmapped page below each kernel stack so overflow faults."}},
  ]},
 {"key": "M2", "name": "Scheduler and SMP", "deps": ["M1"],
  "have": "sched.c (180 lines) round-robin on one CPU, PIT timer (pit.c).",
  "exit": "Preemptive priority scheduling, wait queues, SMP with per-CPU run queues and spinlocks, APIC timer.",
  "jobs": [
   {"title": "Wait queues and sleep without busy polling", "size": "M", "units": [
     U("doc", "Wait queues", "docs/os/SCHED.md"), U("header", "waitq.h", "kernel/include/waitq.h"),
     U("func", "waitq_sleep / waitq_wake", "kernel/sched.c"), U("func", "convert SYS_SLEEP to a timer wait queue", "kernel/syscall.c")]},
   {"title": "Priority round-robin scheduler", "size": "M", "units": [
     U("doc", "Scheduling policy", "docs/os/SCHED.md"), U("func", "priority levels and per-level run queues", "kernel/sched.c"),
     U("test", "host test for run-queue pick order", "tests/sched-pick.c")]},
   {"title": "Spinlocks and interrupt-safe locking", "size": "M", "units": [
     U("header", "spinlock.h with arch atomics", "kernel/include/spinlock.h"), U("func", "x86_64 spinlock using xchg", "arch/x86_64/hal.c"),
     U("func", "aarch64 and riscv64 spinlocks", "arch/aarch64/hal.c", hard=True), U("doc", "Locking rules", "docs/os/SCHED.md")]},
   {"title": "SMP bring-up on x86_64 (LAPIC, IOAPIC, AP trampoline)", "size": "XL", "units": [
     U("doc", "SMP bring-up plan", "docs/os/SMP.md"), U("func", "parse ACPI MADT for CPU list", "kernel/acpi.c", hard=True),
     U("func", "LAPIC init and timer", "kernel/lapic.c", hard=True), U("func", "IOAPIC routing", "kernel/ioapic.c", hard=True),
     U("func", "AP startup trampoline (real mode to long mode)", "boot/ap_trampoline.asm", hard=True),
     U("func", "per-CPU data and run queues", "kernel/sched.c", hard=True)]},
  ]},
 {"key": "M3", "name": "System calls and ABI", "deps": ["M1"],
  "have": "49 syscalls in kernel/syscall.c (open/read/write/fork/exec/wait/pipe/poll/socket/shm/eventfd/display...), contract in docs/contracts/userland-abi.md.",
  "exit": "Documented stable numbering, errno returns, user-pointer validation, POSIX core: lseek, stat, dup2, getdents, clock_gettime, nanosleep, ioctl, signals.",
  "jobs": [
   {"title": "Syscall table documentation", "size": "S", "min": "tiny", "kind": "doc",
    "spec": {"target": "docs/os/SYSCALLS.md", "detail": "List each SYS_ constant from kernel/include/syscall.h with a one-line purpose."}},
   {"title": "User pointer validation (copy_from_user/copy_to_user)", "size": "M", "units": [
     U("header", "uaccess.h", "kernel/include/uaccess.h"), U("func", "copy_from_user with range check", "kernel/uaccess.c"),
     U("func", "copy_to_user", "kernel/uaccess.c"), U("test", "host test for range checks", "tests/uaccess.c"),
     U("func", "use copy helpers in SYS_READ/SYS_WRITE", "kernel/syscall.c")]},
   {"title": "POSIX file syscalls: lseek, stat/fstat, dup/dup2, getdents", "size": "L", "units": [
     U("doc", "New file syscalls", "docs/contracts/userland-abi.md"), U("func", "sys_lseek", "kernel/fd.c"), U("func", "sys_fstat/sys_stat", "kernel/fd.c"),
     U("func", "sys_dup/sys_dup2", "kernel/fd.c"), U("func", "sys_getdents", "kernel/fd.c"), U("func", "libc wrappers", "userland/libc.c")]},
   {"title": "Time syscalls: clock_gettime, nanosleep, RTC", "size": "M", "units": [
     U("func", "CMOS RTC read", "kernel/rtc.c"), U("test", "host test for BCD/date conversion", "tests/rtc.c"),
     U("func", "sys_clock_gettime", "kernel/syscall.c"), U("func", "sys_nanosleep", "kernel/syscall.c")]},
   {"title": "POSIX signals", "size": "XL", "units": [
     U("doc", "Signal model", "docs/os/SIGNALS.md"), U("header", "signal numbers and sigaction struct", "kernel/include/signal.h"),
     U("func", "pending/blocked masks per process", "kernel/proc.c"), U("func", "sys_sigaction", "kernel/syscall.c"),
     U("func", "signal frame delivery on return to user", "boot/interrupts.asm", hard=True), U("func", "sys_sigreturn", "kernel/syscall.c", hard=True)]},
  ]},
 {"key": "M4", "name": "VFS and a real file system", "deps": ["M3"],
  "have": "vfs.c (404 lines) flat in-memory table, diskfs.c (273) AIFS on virtio-blk/NVMe, tools/mkfs.aifs.",
  "exit": "Inode/dentry VFS with a mount table, page cache, tmpfs, devfs, procfs, ext2 read/write, FAT32 for the ESP, fsck.",
  "jobs": [
   {"title": "Inode-based VFS with mount table", "size": "XL", "units": [
     U("doc", "VFS architecture", "docs/os/VFS.md"), U("header", "vnode ops table", "kernel/include/vnode.h"),
     U("func", "mount table and path walk across mounts", "kernel/vfs.c"), U("func", "port the in-memory table to a ramfs vnode backend", "kernel/ramfs.c"),
     U("func", "port AIFS to vnode ops", "kernel/diskfs.c"), U("test", "host test for path walk across mounts", "tests/vfs-mount.c")]},
   {"title": "Block page cache", "size": "L", "units": [
     U("doc", "Page cache", "docs/os/VFS.md"), U("func", "buffer cache keyed by (dev, block)", "kernel/bcache.c"),
     U("test", "host test for LRU eviction", "tests/bcache.c"), U("func", "route diskfs block reads through bcache", "kernel/diskfs.c")]},
   {"title": "devfs and procfs", "size": "M", "units": [
     U("func", "devfs: /dev/console, /dev/null, /dev/zero", "kernel/devfs.c"), U("func", "procfs: /proc/<pid>/status, /proc/meminfo", "kernel/procfs.c")]},
   {"title": "ext2 file system", "size": "XL", "units": [
     U("doc", "ext2 support plan", "docs/os/EXT2.md"), U("header", "ext2 on-disk structs", "kernel/include/ext2.h"),
     U("vectors", "superblock field parsing", "tests/ext2-sb.c"), U("func", "ext2 read inode and block map", "kernel/ext2.c"),
     U("func", "ext2 readdir/lookup", "kernel/ext2.c"), U("func", "ext2 block and inode allocation", "kernel/ext2.c", hard=True),
     U("func", "ext2 write path", "kernel/ext2.c", hard=True)]},
   {"title": "FAT32 read support for the EFI system partition", "size": "L", "units": [
     U("header", "FAT32 BPB and dirent structs", "kernel/include/fat.h"), U("func", "FAT chain walk", "kernel/fat.c"),
     U("func", "8.3 and LFN directory parsing", "kernel/fat.c"), U("test", "host test against a tiny FAT image built by mtools", "tests/fat.c")]},
  ]},
 {"key": "M5", "name": "Process model and ELF loader", "deps": ["M3", "M4"],
  "have": "proc.c (434 lines) fork/exec/wait/pipes, elf.c (355) static ELF64 loader, user programs embedded as *_blob.c.",
  "exit": "exec from the file system with argv/envp/auxv, process groups and sessions, exit status, programs no longer embedded as blobs.",
  "jobs": [
   {"title": "exec loads ELF from the VFS with argv/envp/auxv", "size": "L", "units": [
     U("doc", "Process startup ABI", "docs/contracts/userland-abi.md"), U("func", "build initial user stack with argv/envp/auxv", "kernel/elf.c"),
     U("test", "host test for the stack layout builder", "tests/elf-stack.c"), U("func", "exec path lookup in /bin", "kernel/proc.c"),
     U("wire", "install userland binaries into the disk image instead of blobs", "tools/mkimage")]},
   {"title": "Process groups, sessions and controlling terminal", "size": "M", "units": [
     U("func", "setpgid/getpgid/setsid", "kernel/proc.c"), U("func", "foreground group on the console tty", "kernel/console.c")]},
   {"title": "ELF validation hardening", "size": "M", "units": [
     U("func", "reject overlapping/oversized PT_LOAD segments", "kernel/elf.c"), U("test", "host test with crafted bad ELF headers", "tests/elf-validate.c")]},
  ]},
 {"key": "M6", "name": "Userland libc and shell", "deps": ["M5"],
  "have": "userland/libc.c is 68 lines; coreutils (ls, cat, grep, sort, ...) and a kernel shell (shell.c, 1399 lines).",
  "exit": "A real libc (own core now, musl port later), a POSIX-ish user shell with pipes, redirects and scripts, init in user space.",
  "jobs": [
   {"title": "libc core: string.h, ctype.h, stdlib basics", "size": "L", "units": [
     U("header", "string.h", "userland/include/string.h"), U("func", "memcpy/memmove/memset/memcmp", "userland/string.c"),
     U("vectors", "strlen/strcmp/strncpy behaviour", "tests/libc-string.c"), U("func", "strtol/atoi", "userland/stdlib.c"),
     U("func", "malloc/free over sys_mmap", "userland/malloc.c")]},
   {"title": "libc stdio: printf family and FILE buffering", "size": "L", "units": [
     U("func", "vsnprintf (%d %u %x %s %c %p)", "userland/printf.c"), U("test", "host test for vsnprintf", "tests/libc-printf.c"),
     U("func", "FILE with buffered fputs/fgets", "userland/stdio.c")]},
   {"title": "Port musl libc", "size": "XL", "units": [
     U("doc", "musl port plan", "docs/os/MUSL.md"), U("port", "musl arch/x86_64 syscall glue for CIOS numbering", "third_party/musl", hard=True),
     U("port", "build musl with the CIOS cross toolchain", "tools/build-musl.sh", hard=True), U("port", "pthreads on CIOS threads", "third_party/musl", hard=True)]},
   {"title": "User-space shell with pipes and redirects", "size": "L", "units": [
     U("doc", "csh: the CIOS user shell", "docs/os/SHELL.md"), U("func", "tokenizer with quotes", "userland/sh.c"),
     U("test", "host test for the tokenizer", "tests/sh-lex.c"), U("func", "pipelines and < > >> redirects", "userland/sh.c"),
     U("func", "if/while and script files", "userland/sh.c")]},
  ]},
 {"key": "M7", "name": "Networking stack", "deps": ["M2", "M5"],
  "have": "virtio-net and ENA drivers, ARP, IPv4, UDP, a 264-line TCP subset, DHCP client (dhcp.c), TFTP, socket syscalls.",
  "exit": "Full TCP (retransmit, windows, congestion control), BSD sockets, DNS resolver, IPv6 basics, TLS 1.3 via a ported library, HTTP client.",
  "jobs": [
   {"title": "Complete TCP", "size": "XL", "units": [
     U("doc", "TCP state machine coverage", "docs/os/NET.md"), U("func", "retransmission timer and RTO", "kernel/tcp.c"),
     U("func", "receive window and out-of-order queue", "kernel/tcp.c", hard=True), U("func", "NewReno congestion control", "kernel/tcp.c", hard=True),
     U("func", "TIME_WAIT and FIN handling", "kernel/tcp.c"), U("test", "host test driving the state machine with crafted segments", "tests/tcp-sm.c", hard=True)]},
   {"title": "DNS stub resolver", "size": "M", "units": [
     U("doc", "DNS resolver", "docs/os/NET.md"), U("func", "build DNS A query", "kernel/dns.c"), U("vectors", "DNS name encoding", "tests/dns-name.c"),
     U("func", "parse A answers with compression pointers", "kernel/dns.c"), U("func", "getaddrinfo in libc", "userland/netdb.c")]},
   {"title": "TLS 1.3 by porting BearSSL", "size": "XL", "units": [
     U("doc", "TLS port plan", "docs/os/TLS.md"), U("port", "vendor BearSSL into third_party", "third_party/bearssl", hard=True),
     U("port", "entropy source (RDRAND + jitter)", "kernel/random.c", hard=True), U("port", "CA bundle in the image", "tools/mkimage", hard=True)]},
   {"title": "IPv6 basics", "size": "L", "units": [
     U("func", "IPv6 header parse/build", "kernel/ipv6.c"), U("func", "ICMPv6 neighbor discovery", "kernel/ipv6.c", hard=True), U("func", "SLAAC address", "kernel/ipv6.c")]},
   {"title": "HTTP/1.1 client tool (fetch)", "size": "M", "units": [
     U("func", "HTTP request builder and response parser", "userland/fetch.c"), U("test", "host test for response parsing", "tests/http-parse.c")]},
  ]},
 {"key": "M8", "name": "Users and permissions", "deps": ["M4", "M5"],
  "have": "Single user; policy.c gates agent actions; no uid/gid.",
  "exit": "uid/gid credentials, file modes and ownership, login, /etc/passwd with hashed passwords, capabilities for privileged syscalls.",
  "jobs": [
   {"title": "Credentials and file permissions", "size": "L", "units": [
     U("doc", "Permission model", "docs/os/SECURITY.md"), U("func", "uid/gid/euid in struct proc", "kernel/proc.c"),
     U("func", "mode/owner in vnodes and permission check", "kernel/vfs.c"), U("func", "setuid/getuid syscalls", "kernel/syscall.c"),
     U("test", "host test for permission check matrix", "tests/perm.c")]},
   {"title": "Login and password hashing", "size": "M", "units": [
     U("func", "Argon2 or scrypt via monocypher (crypto_argon2)", "userland/login.c"), U("func", "/etc/passwd parser", "userland/passwd.c"),
     U("vectors", "passwd line parsing", "tests/passwd.c")]},
  ]},
 {"key": "M9", "name": "Package and update system", "deps": ["M7", "M8"],
  "have": "Signed AIUP update packages (Ed25519, AISG trailer), A/B slots, evolve.c, tools/mkupdate and verify-update.",
  "exit": "Package format, signed repository index, pkg install/remove/upgrade over HTTPS, atomic A/B system updates with rollback.",
  "jobs": [
   {"title": "Package format and pkg tool", "size": "L", "units": [
     U("doc", "CIOS package format", "docs/os/PACKAGES.md"), U("func", "pkg manifest parser", "userland/pkg.c"),
     U("func", "install files from a signed package", "userland/pkg.c"), U("test", "host test for manifest parsing", "tests/pkg-manifest.c")]},
   {"title": "Signed repository index and upgrade", "size": "L", "units": [
     U("func", "index signing in tools/mkupdate", "tools/mkupdate.c"), U("func", "pkg upgrade over HTTPS", "userland/pkg.c", hard=True),
     U("doc", "Update and rollback flow", "docs/DEPLOY.md")]},
  ]},
 {"key": "M10", "name": "Hardware drivers", "deps": ["M2", "M4"],
  "have": "PCI enumeration, virtio-blk, virtio-net, polled NVMe, ENA, PS/2, framebuffer, ramfb on aarch64.",
  "exit": "ACPI, AHCI, xHCI USB with HID and mass storage, interrupt-driven NVMe, RTC/HPET, HDA audio, aarch64/riscv64 parity.",
  "jobs": [
   {"title": "ACPI via ACPICA port", "size": "XL", "units": [U("doc", "ACPI plan", "docs/os/ACPI.md"), U("port", "vendor ACPICA and OS layer", "third_party/acpica", hard=True), U("port", "power off and reboot through ACPI", "kernel/acpi.c", hard=True)]},
   {"title": "AHCI SATA driver", "size": "L", "units": [U("header", "AHCI HBA structs", "kernel/include/ahci.h"), U("func", "port init and identify", "kernel/ahci.c", hard=True), U("func", "DMA read/write", "kernel/ahci.c", hard=True)]},
   {"title": "xHCI USB host with HID and mass storage", "size": "XL", "units": [U("doc", "USB stack plan", "docs/os/USB.md"), U("func", "xHCI rings and commands", "kernel/xhci.c", hard=True), U("func", "USB enumeration", "kernel/usb.c", hard=True), U("func", "HID keyboard and mouse", "kernel/usb_hid.c", hard=True), U("func", "USB mass storage (BOT/SCSI)", "kernel/usb_msc.c", hard=True)]},
   {"title": "Interrupt-driven NVMe with MSI-X", "size": "L", "units": [U("func", "MSI-X capability setup in pci.c", "kernel/pci.c", hard=True), U("func", "NVMe completion interrupts", "kernel/nvme.c", hard=True)]},
  ]},
 {"key": "M11", "name": "Graphics and compositor", "deps": ["M6", "M10"],
  "have": "Framebuffer GUI in kernel (gui.c), user compositor blob, shm/damage IPC, display claim syscalls.",
  "exit": "User-space compositor owns the display, window manager, TrueType fonts, a widget toolkit, virtio-gpu, later a software OpenGL (Mesa llvmpipe).",
  "jobs": [
   {"title": "Compositor owns the framebuffer", "size": "L", "units": [U("doc", "Display server protocol", "docs/os/DISPLAY.md"), U("func", "kernel stops painting the desktop when a compositor claims the display", "kernel/display.c"), U("func", "window list and z-order in the compositor", "userland/compositor.c"), U("func", "input focus routing", "userland/compositor.c")]},
   {"title": "TrueType font rendering (stb_truetype)", "size": "M", "units": [U("port", "vendor stb_truetype", "third_party/stb", hard=True), U("func", "glyph cache and text drawing", "userland/font.c")]},
   {"title": "virtio-gpu driver", "size": "L", "units": [U("func", "virtio-gpu 2D resource and scanout", "kernel/virtio_gpu.c", hard=True)]},
   {"title": "Software OpenGL via Mesa llvmpipe", "size": "XL", "units": [U("port", "Mesa build for CIOS (needs C++ runtime, pthreads)", "third_party/mesa", hard=True)]},
  ]},
 {"key": "M12", "name": "Web browser (port an existing engine; must run grok.com)", "deps": ["M6", "M7", "M11"],
  "have": "Nothing browser-specific yet; httpserv and nc exist.",
  "exit": "A ported engine renders modern sites with JavaScript, TLS 1.3, WebSockets and fonts, and grok.com works.",
  "jobs": [
   {"title": "Browser prerequisites audit", "size": "S", "min": "tiny", "kind": "doc",
    "spec": {"target": "docs/os/BROWSER.md", "detail": "What a ported engine needs from CIOS: POSIX libc, pthreads, mmap, C++ runtime, sockets, TLS, fonts, a compositor surface. Grok.com needs a modern JavaScript engine."}},
   {"title": "NetSurf port as the first browser", "size": "XL", "units": [U("doc", "NetSurf port plan", "docs/os/BROWSER.md"), U("port", "NetSurf framebuffer frontend on the CIOS compositor", "third_party/netsurf", hard=True)]},
   {"title": "C++ runtime (libc++ / libc++abi / libunwind)", "size": "XL", "units": [U("port", "build libc++ against musl for CIOS", "third_party/llvm-runtimes", hard=True)]},
   {"title": "Port a modern engine (Ladybird, WPE WebKit, or Chromium) to run grok.com", "size": "XL", "units": [U("doc", "Engine choice and port plan", "docs/os/BROWSER.md"), U("port", "engine platform layer for CIOS", "third_party/engine", hard=True), U("port", "JavaScript engine JIT or interpreter mode on CIOS", "third_party/engine", hard=True), U("port", "WebSockets, fetch and TLS integration", "third_party/engine", hard=True)]},
  ]},
 {"key": "M13", "name": "Editions", "deps": ["M9", "M12"],
  "have": "Vision only (Native first; Linux KDE/GNOME; Activist; Financial with contrib/finance; Military; Kali-like; STEM).",
  "exit": "Each edition is a package set plus defaults built from one base image.",
  "jobs": [
   {"title": "Edition profiles", "size": "M", "units": [U("doc", "Editions overview", "docs/os/EDITIONS.md"), U("wire", "edition manifest format and image builder flag", "tools/mkimage")]},
  ]},
]
