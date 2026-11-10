# Roadmap — Conscious Intelligence Operating System (CIOS)

This note shipped with the Conscious Intelligence Operating System (CIOS) source. Phase numbers in this file can lag `VERSION`.

**Version:** 0.25.0  
**Last updated:** 2026-11-06

## Vision

CIOS is a small, multi-arch teaching and research OS:

1. **Understandable** — subsystems readable in a weekend  
2. **Multi-arch** — x86_64, aarch64, riscv64  
3. **Bootable artifacts** — ISO / ELF under QEMU  
4. **Incremental** — every milestone stays bootable  

Not a Linux replacement; not full POSIX soon.

---

## Architecture status (0.25.0)

| Capability | x86_64 | aarch64 | riscv64 |
|------------|--------|---------|---------|
| Boot + serial | [x] | [x] | [x] |
| Arch HAL | [x] | [x] | [x] |
| PMM | [x] | [x] | [x] |
| Timer / IRQ | [x] PIT | [x] GIC+CNTP | [x] SBI |
| Proc + syscalls | [x] | [x] | [x] |
| VFS / ramfs | [x] | [x] | [x] |
| Shell | [x] full + portable | [x] portable | [x] portable |
| Framebuffer GUI | [x] mouse+dirty | [~] ramfb | [ ] |
| virtio-blk + AIFS | [x] PCI | [x] MMIO | [x] MMIO |
| virtio-net TX/RX | [x] PCI | [x] MMIO | [x] MMIO |
| ARP | [~] | [x] | [x] |
| IPv4 + ICMP | [~] | [x] | [x] |
| UDP + DNS stub | [~] | [x] | [x] |
| DHCP client | [~] | [x] | [x] |
| ELF64 loader | [x] | [ ] | [ ] |
| Mini libc + file syscalls | [x] | partial | partial |
| User mode (ring3) | [x] | [ ] | [ ] |

---

## Forward plan (post-0.24.0)

### Phase A — Network usable (0.13–0.15)

- **A1** IPv4 + ICMP (`ping`) — done in 0.13.0
- **A2** UDP send/recv + DNS A-query stub — done in 0.14.0
- **A3** DHCP client — done in 0.15.0
- **A4** fuller DNS / TFTP (optional)

### Phase B — Userspace & ABI (0.16–0.18)

- **B1** ELF64 loader — done in 0.16.0
- **B2** Mini libc — done in 0.16.0
- **B3** User/kernel split (x86 first) — done in 0.16.0
- **B4** File syscalls (`open`/`read`/`write`/`close`) — done in 0.16.0
- **B5** Per-process address spaces / fork (later)

### Phase C — Storage parity (0.19–0.20)

- **C1** virtio-blk-pci on x86 — done in 0.19.0
- **C2** Host `mkfs.aifs` — done in 0.19.0
- **C3** Init from disk — done in 0.19.0

### Phase D — Platform parity (0.21–0.23)

- **D1** virtio-net-pci on x86 — done in 0.21.0
- **D2** FB on aarch64 (ramfb) — done in 0.21.0 (basic)
- **D3** Unified `make test` smoke suite — done in 0.21.0

### Phase E — Evolution tooling (0.22)

- **E1–E4** AIUP, A/B slots, CI, UDP fetch — done in 0.22.0

### Phase F — Desktop polish & input (0.23)

- **F1–F4** dirty redraw, mouse, screenshots, system stats — done

### Phase G — Userspace GUI foundation (0.24)

- **G1** SYS_FB_INFO / SYS_FB_FILL / SYS_FB_TEXT / SYS_POLL_IN — done
- **G2** Userspace `bin/guihello` ELF draws via syscalls — done
- **G3** Mini libc FB wrappers — done
- **G4** Full compositor / damage protocol (later)


- **F1** Dirty redraw + live system stats (net/disk/evolve) — done
- **F2** PS/2 mouse, click-to-focus, title-bar drag — done
- **F3** Screenshot to VFS (`shots/*.ppm`) — done
- **F4** Taskbar clock/version/cursor readout — done


- **E1** AIUP packages + CRC-32 verify — done in 0.22.0
- **E2** A/B slots, stage/commit/rollback — done in 0.22.0
- **E3** Host `mkupdate` + CI smoke/checksums — done in 0.22.0
- **E4** UDP fetch (best-effort under SLIRP) — done in 0.22.0

---

## GUI roadmap

![CIOS Desktop (QEMU screendump)](gui-screenshot.png)

*CIOS kernel desktop on x86_64 under QEMU — Multiboot framebuffer, Tokyo Night palette, taskbar and windows (Welcome / Files / System).*


Graphics are a **first-class track**, parallel to network/userspace but with clear dependencies.

### Current (0.12.1)

| Item | Status |
|------|--------|
| x86 Multiboot2 framebuffer | Done |
| Software rendering (`fb_*`) | Done |
| Kernel desktop (windows, taskbar, focus) | Done (M6) |
| Boot splash | Done |
| Input: keyboard (PS/2) | Done |
| Mouse | Not started |
| aarch64 / riscv64 display | Not started |
| Userspace GUI / compositor | Not started |

### G0 — Stabilize x86 desktop (0.13 parallel)

**Goal:** GUI remains usable while other phases land.

- [ ] Double-buffer or dirty-region redraw (reduce flicker)
- [ ] Mouse cursor (PS/2 or USB HID later): move + click to focus windows  
- [ ] Drag title bar to move windows  
- [ ] Shell `gui` stays the entry point; quit returns to text shell cleanly  
- [ ] System window: live mem, ticks, net (tx/rx), ARP cache summary  

**Depends on:** existing FB only.

### G1 — Input & window manager polish (0.14–0.16)

- [ ] Simple WM API in-kernel: create/show/hide/move/focus  
- [ ] Click-to-focus + z-order  
- [ ] Text widgets: label, button (hit-test), single-line field  
- [ ] Desktop icons → open About / Files / System  
- [ ] Optional: bitmap font upgrade (8×16 or PSF)

### G2 — Multi-arch display (0.17–0.20) — aligns with Phase D2

| Arch | Target | Notes |
|------|--------|-------|
| aarch64 | QEMU `ramfb` or virtio-gpu | Probe FW/DT or well-known QEMU setup |
| riscv64 | ramfb / virtio-gpu on `virt` | Same portable `fb` ops |
| Shared | `arch_fb_init` / `arch_fb_info` in HAL | Keep `fb_clear`, `fb_fill_rect`, `fb_draw_string` portable |

- [ ] HAL framebuffer contract (`arch_hal` or `fb_hal.h`)  
- [ ] Same desktop code path on all arches when `fb_active()`  
- [ ] Serial-only machines: no crash; `gui` prints “no display”

### G3 — Userspace GUI (0.18–0.22) — after Phase B

**Goal:** apps draw without living in the kernel.

- [ ] Syscalls: `fb_map` / `fb_info` / `fb_flush` (or shared memory FB)  
- [ ] Optional: `poll` input events (key/mouse)  
- [ ] Single **compositor** process: owns real FB; clients send damage rects  
- [ ] First client: terminal emulator (shell over PTY or message port)  
- [ ] Second client: file browser (VFS list/read)

**Depends on:** ELF loader, user mode, file syscalls (Phase B).

### G4 — Look & toolkit (later)

- [ ] Shared widget library (userspace): window chrome, list, scroll  
- [ ] Theme (keep Tokyo Night palette as default)  
- [ ] Optional double-click, resize grips  
- [ ] Screenshot to AIFS (`/shots/…`) for docs  

### G5 — Stretch (research, not committed)

- [ ] virtio-gpu 2D / resource blobs  
- [ ] Hardware cursor plane  
- [ ] Wayland-like protocol (only if compositor proves stable)  
- [ ] Touch input (virtio-input)

---

## GUI + other phases (how they mesh)

```
Phase A (net)     → System window shows ping/UDP stats
Phase B (user)    → unlocks G3 userspace GUI
Phase C (disk)    → icons, wallpapers, font files from AIFS
Phase D (parity)  → G2 multi-arch display
Phase E (evolve)  → GUI “update available” panel (optional)
```

Suggested interleaving:

| Version | Core | GUI |
|---------|------|-----|
| 0.13 | ICMP ping | G0 dirty redraw + system stats |
| 0.14 | UDP | G1 mouse + click-to-focus |
| 0.16 | ELF loader | G1 widgets |
| 0.17–0.18 | User mode | G2 aarch64 FB **or** G3 fb_map |
| 0.20+ | Storage/net PCI | G3 compositor + terminal app |

---

## Principles (GUI-specific)

1. **Kernel desktop is a bootstrap**, not the end state — move to userspace when B lands.  
2. **Software render first** — no GPU requirement for teaching clarity.  
3. **Graceful without FB** — all arches must boot headless.  
4. **One palette / one font** until toolkit exists — consistency over features.  
5. **QEMU display targets** before real HDMI hardware.

---

## Out of scope (GUI)

- Full browser, video playback, 3D  
- Multi-seat, accessibility suite  
- Matching macOS/Win11 fidelity  

---

## Historical milestones (done)

- M0–M4 foundation, PMM, IRQ, proc, VFS/shell  
- M5 virtio-blk + AIFS  
- M6 x86 desktop polish  
- M7–M8 virtio-net TX/RX  
- M9 ARP client (+ RX fix in 0.12.1)
