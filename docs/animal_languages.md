## Assign concrete purposes to the thirteen empty animal‑language folders

The thirteen empty directories under the language workspace will each host a distinct experimental language runtime. All projects remain paper‑only and are exercised on the CIOS testnet; no mainnet keys, wallets, or live networking are introduced. Development follows CIOS best practices: additive commits, CI‑gated merges, and unified‑diff patches applied with `git apply`.

1. **cat** – Minimal scripting language for console utilities, built on `kernel/console.c`.  
2. **dog** – Safe systems language targeting the block layer via `kernel/block.c`.  
3. **fox** – Event‑driven DSL for `kernel/eventfd.c` and `kernel/observe.c`.  
4. **owl** – Declarative configuration language for networking using `kernel/ena.c` and `kernel/dhcp.c`.  
5. **bee** – Tiny functional language exercising memory‑pool APIs in `kernel/heap.c`.  
6. **wolf** – Parallel compute language leveraging the scheduler in `kernel/sched.c`.  
7. **eel** – Network packet description language for `kernel/virtio_net.c` and `kernel/tcp.c`.  
8. **hare** – Fast interpreted language for input handling via `kernel/ps2.c`.  
9. **lynx** – Secure sandbox language exercising exception handling in `kernel/except.c`.  
10. **panda** – High‑level data‑flow language for the VFS using `kernel/vfs.c` and `kernel/diskfs.c`.  
11. **swan** – Graphics shader language built on the framebuffer subsystem `kernel/fb.c`.  
12. **turtle** – Persistent scripting tied to the journal subsystem `kernel/journal.c`.  
13. **yak** – Diagnostic language for CPU and PCI introspection using `kernel/cpu.c` and `kernel/pci.c`.  

Each language will be compiled with `kernel/cc.c`, exercised through isolated test vectors, and merged only after CI reports green. This roadmap expands CIOS’s language ecosystem while preserving kernel stability and test‑only constraints.
