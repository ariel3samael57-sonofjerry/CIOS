#pragma once
/*
 * CIOS Architecture HAL contract
 *
 * Each arch (x86_64, aarch64, riscv64) implements these primitives.
 * Full kernel subsystems (PMM, VFS, shell, …) call only this surface
 * plus portable C — never arch-private headers from shared code.
 *
 * Status legend in ROADMAP.md:
 *   [x] implemented   [~] partial   [ ] planned
 */

#include <stdint.h>
#include <stddef.h>

/* ---- console ---- */
void arch_console_init(void);
void arch_putchar(char c);
void arch_write(const char *s);
/* returns 0 if no input available; else character */
int  arch_getchar(void);

/* ---- CPU / identity ---- */
void arch_cpu_init(void);
void arch_cpu_report(void);
const char *arch_name(void);          /* "x86_64" | "aarch64" | "riscv64" */

/* ---- time ---- */
void arch_timer_init(uint32_t hz);    /* may be no-op on early ports */
uint64_t arch_timer_ticks(void);

/* ---- interrupts (optional on early ports) ---- */
void arch_irq_init(void);
void arch_irq_enable(void);
void arch_irq_disable(void);

/* ---- physical memory (from firmware/bootloader) ---- */
struct arch_mem_region {
    uint64_t base;
    uint64_t length;
    uint32_t type;   /* 1 = usable RAM */
};
int arch_mem_regions(struct arch_mem_region *out, int max);

/* ---- halt / idle ---- */
void arch_halt(void);
void arch_idle(void);

/* Portable PMM (M1) — implemented in kernel/pmm_portable.c */
void     pmm_portable_init(void);
uint64_t pmm_portable_alloc(void);
void     pmm_portable_free(uint64_t paddr);
uint64_t pmm_portable_free_count(void);
uint64_t pmm_portable_total_count(void);
void     pmm_portable_report(void);
int      pmm_portable_selftest(void);

/* Portable shell (M4) */
void shell_port_run(void);
void shell_port_demo(void);
