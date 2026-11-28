#include <stdint.h>
#include "../../kernel/include/arch_hal.h"

#define UART0_BASE 0x10000000UL
#define UART_THR   (*(volatile uint8_t *)(UART0_BASE + 0x00))
#define UART_LSR   (*(volatile uint8_t *)(UART0_BASE + 0x05))

static volatile uint64_t ticks;
static uint64_t interval_us;
static int timer_irq_live;

extern void riscv_trap_entry(void);

void arch_putchar(char c) {
    while ((UART_LSR & 0x20) == 0)
        ;
    UART_THR = (uint8_t)c;
}

void arch_write(const char *s) {
    while (*s) {
        if (*s == '\n')
            arch_putchar('\r');
        arch_putchar(*s++);
    }
}

void arch_console_init(void) {}

int arch_getchar(void) {
    /* LSR bit 0 = data ready */
    if (!(UART_LSR & 0x01))
        return 0;
    return (int)(*(volatile uint8_t *)(UART0_BASE + 0x00));
}
const char *arch_name(void) { return "riscv64"; }
void arch_cpu_init(void) {}
void arch_cpu_report(void) {
    arch_write("CPU: RISC-V RV64 — QEMU virt (OpenSBI)\n");
    arch_write("     features: sbi-timer");
    if (timer_irq_live) arch_write(" irq");
    arch_write("\n");
}

static void sbi_set_timer(uint64_t stime) {
    register uint64_t a0 __asm__("a0") = stime;
    register uint64_t a6 __asm__("a6") = 0;      /* FID */
    register uint64_t a7 __asm__("a7") = 0x54494D45; /* TIME extension */
    __asm__ volatile ("ecall" : "+r"(a0) : "r"(a6), "r"(a7) : "memory");
    /* legacy fallback */
    if (a0 == (uint64_t)-1 || a0 == (uint64_t)-2) {
        a0 = stime;
        a7 = 0;
        __asm__ volatile ("ecall" : "+r"(a0) : "r"(a7) : "memory");
    }
}

static uint64_t read_time(void) {
    uint64_t v;
    __asm__ volatile ("rdtime %0" : "=r"(v));
    return v;
}

void riscv_timer_irq_handler(void) {
    uint64_t scause;
    __asm__ volatile ("csrr %0, scause" : "=r"(scause));
    /* Supervisor timer interrupt: interrupt bit + code 5 */
    if ((scause >> 63) && ((scause & 0xFF) == 5)) {
        ticks++;
        sbi_set_timer(read_time() + interval_us);
        /* clear STIP is done by SBI set_timer */
    }
}

void arch_irq_init(void) {
    uint64_t addr = (uint64_t)riscv_trap_entry;
    __asm__ volatile ("csrw stvec, %0" :: "r"(addr));
    /* enable supervisor timer interrupt in sie */
    __asm__ volatile ("csrs sie, %0" :: "r"(1UL << 5));
}

void arch_irq_enable(void)  { __asm__ volatile ("csrsi sstatus, 2"); }
void arch_irq_disable(void) { __asm__ volatile ("csrci sstatus, 2"); }

void arch_timer_init(uint32_t hz) {
    if (!hz) hz = 100;
    /* QEMU clock often 10MHz for rdtime */
    interval_us = 10000000ULL / hz;
    ticks = 0;
    timer_irq_live = 0;
    arch_irq_init();
    sbi_set_timer(read_time() + interval_us);
    arch_irq_enable();

    uint64_t start = read_time();
    uint64_t deadline = start + 2000000; /* ~200ms at 10MHz */
    uint64_t seen = ticks;
    while (read_time() < deadline) {
        if (ticks > seen) { timer_irq_live = 1; break; }
        __asm__ volatile ("wfi");
    }
}

uint64_t arch_timer_ticks(void) {
    if (timer_irq_live)
        return ticks;
    return read_time() / 100000; /* ~100Hz units */
}

int arch_mem_regions(struct arch_mem_region *out, int max) {
    if (max < 1) return 0;
    out[0].base = 0x80000000ULL;
    out[0].length = 256ULL * 1024 * 1024;
    out[0].type = 1;
    return 1;
}

void arch_halt(void) { for (;;) __asm__ volatile ("wfi"); }
void arch_idle(void) { __asm__ volatile ("wfi"); }

/* riscv64 spinlock using AMO (job #101).
 * AMOSWAP.W.AQ atomically swaps 1 into the lock word and returns the old
 * value in a single instruction (requires the A extension, present on the
 * QEMU virt target). The .AQ (acquire) annotation orders later accesses
 * after the acquire. spin_lock retries while the old value was 1 (held).
 * spin_unlock swaps 0 back with .RL (release) semantics, so prior
 * accesses are visible before the lock is released.
 */
void spin_lock(spinlock_t *lock) {
    uint32_t prev;
    do {
        __asm__ volatile ("amoswap.w.aq %0, %2, %1"
                          : "=r" (prev)
                          : "A" (lock->lock), "r" ((uint32_t)1)
                          : "memory");
    } while (prev != 0);
}

void spin_unlock(spinlock_t *lock) {
    __asm__ volatile ("amoswap.w.rl x0, x0, %0"
                      :: "A" (lock->lock)
                      : "memory");
}
