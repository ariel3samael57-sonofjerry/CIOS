# Skynet / CIOS boot sequence (M0 milestone)

Job #2550. Paper document; no code changes. Written from the sources on
`main` (`boot/entry.asm`, `boot/linker.ld`, `boot/grub.cfg`,
`boot/limine.conf`, `kernel/kernel.c` and the init functions it calls). It
was not checked by booting the image (CIOS is not booted on EC2).
`tests/boot-sequence-doc.sh` checks that the call order below still matches
`kernel/kernel.c`.

M0 in the roadmap means the foundation: Multiboot2 entry, memory map, PMM,
interrupts and the first kernel services (`docs/ROADMAP.md`: "M0–M4
foundation, PMM, IRQ, proc, VFS/shell").

## 1. Loader

- **GRUB** (`boot/grub.cfg`) loads a Multiboot2 ELF: `/boot/slot_a.img`
  (default), `/boot/slot_b.img` (`cios.slot=B`), the older
  `/boot/aios-kernel.elf`, or slot A with `cios.gui=0` for a text-only shell.
  Serial is COM1 at 115200.
- **Limine** (`boot/limine.conf`) loads `/boot/aios-kernel.elf` with
  `protocol: multiboot2` and `cios.gui=0` (headless).
- The kernel is linked at **64 MiB** (`boot/linker.ld`). 1 MiB is not used
  because OVMF keeps an ACPI NVS hole at 8 MiB. 32 MiB is not used because
  it is `USER_BASE`, the 4 MiB window that `exec` copies user programs into.

## 2. 32-bit entry (`boot/entry.asm`, `start`)

1. The Multiboot2 header (magic `0xE85250D6`) asks for a 1024x768x32
   framebuffer (tag 5) and ends with the end tag.
2. `cli`. The loader's `eax` (magic) and `ebx` (info pointer) are saved to
   `mb_magic` and `mb_info`.
3. The three boot page tables in `.bootpt` (`pml4_boot`, `pdpt_boot`,
   `pd_boot`, 4 KiB each) are zeroed. PML4[0] points to PDPT[0], which points
   to the PD. The PD holds 512 entries of 2 MiB pages (`0x83`: present,
   writable, huge). The result is an **identity map of the first 1 GiB**.
4. CR3 is set to `pml4_boot`. CR4 gets PAE, OSFXSR and OSXMMEXCPT. EFER
   (MSR `0xC0000080`) gets LME. CR0 clears EM (so SSE and `mfence` do not
   fault) and sets MP and PG.
5. `lgdt` loads `gdt64`, then a far jump to `0x08:long_mode`.

GDT layout: null, kernel code `0x08`, kernel data `0x10`, user code `0x18`
(DPL 3), user data `0x20` (DPL 3), and two quadwords for the TSS. `tss64`
is 104 bytes.

## 3. 64-bit entry (`long_mode`)

The data segments are loaded with `0x10` and `rsp` is set to `stack_top`
(32 KiB boot stack in `.bss`; a separate 16 KiB `tss_stack` is used for
ring transitions). The code then calls
`kernel_main(edi = magic, esi = info)`. If `kernel_main` ever returns, the
CPU halts in a `hlt` loop.

## 4. `kernel_main` order (`kernel/kernel.c`)

| # | Step | Notes |
|---|---|---|
| 1 | `console_clear`, `journal_init` | The journal starts before the first log line, so "multiboot2 ok" stays in the ring. |
| 2 | Magic check `0x36d76289` | A wrong magic prints "Bad magic" and calls `kernel_panic("not Multiboot2")`. |
| 3 | `mb2_parse(info)`, print cmdline, arch, build slot | The cmdline comes from the Multiboot2 tags. |
| 4 | `cpu_init`, `cpu_report` | |
| 5 | `fb_init(info)` | Framebuffer discovery. It is mapped later, in step 10. |
| 6 | `gdt_init`, `idt_init`, `gdt_load_tss`, `pit_init(100)` | 100 Hz timer IRQ drives `sched_tick` (M2). |
| 7 | `proc_init`, `damage_init`, `observe_init`, `policy_init`, `agent_init` | Process table; saves the kernel CR3. |
| 8 | `service_init`, `service_boot_defaults`, `service_load_units`, `recover_boot`, `service_apply_units` | Service units and the clean-shutdown marker (see findings). |
| 9 | `learn_init`, `display_init`, `a11y_init`, `shm_init`, `eventfd_init`, `learn_sample`, `learn_update`, `learn_export` | Writes `var/lib/learn.weights`. |
| 9b | `proc_spawn("kworker")` | Prints the M3 syscall list. |
| 10 | `pmm_init(info)`, `pmm_report`, `pmm_portable_init` + self-test, `fb_map`, `fb_report` | Physical frames become available here. The kernel heap (`kernel/heap.c`) grows with `pmm_alloc_frame`. |
| 11 | `vfs_init`, `fd_init` | Ramfs gets its default files and the built-in user ELFs (`bin/hello`, `bin/nc`, …). |
| 12 | `evolve_init`, `evolve_boot_set_active(slot)`, `evolve_boot_report` | A/B slot from `mb2_boot_slot()`. |
| 13 | `block_init`, then `diskfs_mount` | Phase C: NVMe or virtio-blk plus the AIFS mount. Otherwise "no nvme or virtio-blk". |
| 14 | `net_init`, then ARP/IPv4/TCP/sockets/UDP/DHCP, gateway ARP, ICMP ping, DNS test | Only when virtio-net is present. |
| 15 | Framebuffer splash, `cc_compile`/`cc_run` self-test | Expects 55 (sum 1..10). |
| 16 | GUI or shell | With a framebuffer and no `cios.gui=0`: `elf_exec("bin/compositor")`, then `bin/init`, then the kernel `gui_run()`. Otherwise `shell_port_demo()`. |
| 17 | `recover_mark_clean`, `shell_run`, `cpu_halt` | Writes `var/run/boot.ok` and syncs diskfs. |

## 5. Findings from reading the order (to verify on a test VM)

These are ordering risks seen in the source. They have not been reproduced
on a booted image. Each needs a QEMU run on a test VM before anything is
changed.

1. **Ramfs writes before `vfs_init` are wiped.** `vfs_init`
   (`kernel/vfs.c`) starts by clearing every `files[i].used`. Before that,
   step 8 writes `etc/svc/*.unit` (`service_load_units`, `kernel/service.c`)
   and `var/run/boot.ok` (`recover_boot`, `kernel/recover.c`), and step 9
   writes `var/lib/learn.weights` (`learn_export`, `kernel/learn.c`). Those files would not exist
   after step 11, so later readers fall back to defaults.
2. **The clean-boot marker is read before the disk is mounted.**
   `recover_boot` (step 8) reads `var/run/boot.ok` from the ramfs before
   `diskfs_mount` (step 13). If the marker only survives a reboot through
   diskfs, every boot reports "unclean shutdown or first boot". The journal
   is still merged either way.
3. **PMM starts after process and service init.** None of the step 7–9 init
   functions call `kmalloc` or `pmm_alloc` directly (checked by grep). Any
   future allocation in those functions would fail, because the heap grows
   from PMM frames and PMM only starts in step 10.

A safe fix order, to try on a test VM only: move `vfs_init`/`fd_init` before
step 8, and run `recover_boot` after `diskfs_mount`. Check that
`etc/svc/*.unit`, `var/lib/learn.weights` and `var/run/boot.ok` survive,
and that a clean reboot reports "clean boot marker found".

## 6. Related files

- Host-testable boot memory-map parser: `kernel/boot_memory_map_parser.c`,
  `tests/host/boot_memory_map.c`, `test/boot_memory_map_test.c`.
- Skynet M0 bytecode loop test: `test/skynet_m0_bytecode_loop.c`.
- VFS notes: `docs/os/VFS.md`. ELF validation: `skynet/boot/elf_validator.c`.
