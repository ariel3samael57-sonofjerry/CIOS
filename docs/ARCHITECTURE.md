# Architecture — Conscious Intelligence Operating System (CIOS)

This note shipped with the Conscious Intelligence Operating System (CIOS) source.

## Tree

```
CIOS-kernel/
  arch/
    aarch64/     # entry.S, hal.c, kmain.c, linker.ld
    riscv64/
    x86_64/      # reserved; current x86 still under boot/ + kernel/
  boot/          # x86_64 Multiboot2 + asm
  kernel/        # shared + x86-heavy subsystems (migrating behind HAL)
    include/
      arch_hal.h
      kernel.h
  docs/
    ROADMAP.md
    ARCHITECTURE.md
```

## HAL

All new portable code should depend on `kernel/include/arch_hal.h` only:

- console (`arch_write`, `arch_putchar`)
- CPU report
- timer ticks
- IRQ enable/disable
- memory regions
- halt / idle

x86_64 still uses historical `console_*` / `pit_*` names; M1 wraps them.

## Boot flow

**x86_64:** GRUB Multiboot2 → long mode → `kernel_main`  
**aarch64:** QEMU `-kernel` ELF @ 0x40080000 → `_start` → `kmain`  
**riscv64:** OpenSBI → kernel ELF @ 0x80200000 → `_start` → `kmain`  

## Toolchain

| Arch | Compiler | QEMU |
|------|----------|------|
| x86_64 | host `gcc` + nasm | `qemu-system-x86_64` |
| aarch64 | `aarch64-linux-gnu-gcc` | `qemu-system-aarch64 -machine virt` |
| riscv64 | `riscv64-linux-gnu-gcc` | `qemu-system-riscv64 -machine virt` |
