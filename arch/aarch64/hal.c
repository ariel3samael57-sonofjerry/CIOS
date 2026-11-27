#include <stdint.h>
#include "../../kernel/include/arch_hal.h"

#define SPINLOCK_INIT(x) ((x) = 0)
#define SPINLOCK_ACQUIRE(x) \
    do { \
        while (__atomic_load_n((x), __ATOMIC_SEQ_CST)) {} \
        __atomic_store_n((x), 1, __ATOMIC_SEQ_CST); \
    } while (0)
#define SPINLOCK_RELEASE(x) __atomic_store_n((x), 0, __ATOMIC_SEQ_CST)
#include <stdint.h>
#include "../../kernel/include/arch_hal.h"

#define UART0_BASE 0x09000000UL
#define UART_DR    (*(volatile uint32_t *)(UART0_BASE + 0x00))
#define UART_FR    (*(volatile uint32_t *)(UART0_BASE + 0x18))

/* QEMU virt GICv2 */
#define GICD_BASE  0x08000000UL
#define GICC_BASE  0x08010000UL
#define GICD_CTLR  (*(volatile uint32_t *)(GICD_BASE + 0x000))
#define GICD_ISENABLER(n) (*(volatile uint32_t *)(GICD_BASE + 0x100 + 4*(n)))
static volatile uint32_t spinlock;
#define GICD_ITARGETSR(n) (*(volatile uint32_t *)(GICD_BASE + 0x800 + 4*(n)))
#define GICD_IPRIORITYR(n) (*(volatile uint32_t *)(GICD_BASE + 0x400 + 4*(n)))
#define GICC_CTLR  (*(volatile uint32_t *)(GICC_BASE + 0x000))
#define GICC_PMR   (*(volatile uint32_t *)(GICC_BASE + 0x004))
#define GICC_IAR   (*(volatile uint32_t *)(GICC_BASE + 0x00C))
#define GICC_EOIR  (*(volatile uint32_t *)(GICC_BASE + 0x010))

/* PPI 27 = virtual timer; PPI 30 = non-secure physical timer */
#define TIMER_IRQ  30

    }
extern char vectors[];

static volatile uint64_t ticks;
static uint64_t timer_interval_ticks;
static int timer_irq_live;

void arch_putchar(char c) {
}
    while (UART_FR & (1u << 5))
        ;
    UART_DR = (uint32_t)c;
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
    /* FR bit 4 = RX empty */
    if (UART_FR & (1u << 4))
        return 0;
    return (int)(UART_DR & 0xFF);
}

const char *arch_name(void) { return "aarch64"; }

void arch_cpu_init(void) {}
void arch_cpu_report(void) {
    arch_write("CPU: ARM64 (AArch64) — QEMU virt\n");
    arch_write("     features: generic-timer");
    SPINLOCK_ACQUIRE(&spinlock);
    if (timer_irq_live) arch_write(" gic-timer-irq");
    arch_write("\n");
    SPINLOCK_RELEASE(&spinlock);
}

static uint64_t read_cntfrq(void) {
    uint64_t v;
    __asm__ volatile ("mrs %0, cntfrq_el0" : "=r"(v));
    return v;
static volatile uint32_t spinlock;
}

static uint64_t read_cntpct(void) {
    uint64_t v;
    __asm__ volatile ("isb; mrs %0, cntpct_el0" : "=r"(v));
    return v;
}

static void write_cntp_tval(uint64_t v) {
    __asm__ volatile ("msr cntp_tval_el0, %0" :: "r"(v));
}

static void write_cntp_ctl(uint64_t v) {
    __asm__ volatile ("msr cntp_ctl_el0, %0" :: "r"(v));
    __asm__ volatile ("isb");
}
SPINLOCK_ACQUIRE(&spinlock);

void arch_timer_irq_handler(void) {
    uint32_t iar = GICC_IAR;
    uint32_t id = iar & 0x3FF;
    if (id == TIMER_IRQ) {
        ticks++;
        write_cntp_tval(timer_interval_ticks);
        SPINLOCK_RELEASE(&spinlock);
    }
    if (id < 1020)
        GICC_EOIR = iar;
}

void arch_irq_init(void) {
    /* Vector table */
    SPINLOCK_ACQUIRE(&spinlock);
    __asm__ volatile ("msr vbar_el1, %0" :: "r"(vectors));
    __asm__ volatile ("isb");

    /* GICv2: enable distributor + CPU interface */
    GICD_CTLR = 1;
    GICC_CTLR = 1;
    GICC_PMR  = 0xFF;

    /* Enable timer PPI (IRQ 30): ISENABLER0 bit 30 */
    GICD_ISENABLER(0) = (1u << TIMER_IRQ);
    /* Priority */
    GICD_IPRIORITYR(TIMER_IRQ / 4) = 0x80808080;
    SPINLOCK_RELEASE(&spinlock);
}

void arch_irq_enable(void)  { __asm__ volatile ("msr daifclr, #2"); }
void arch_irq_disable(void) { __asm__ volatile ("msr daifset, #2"); }

void arch_timer_init(uint32_t hz) {
    uint64_t frq = read_cntfrq();
    SPINLOCK_ACQUIRE(&spinlock);
    if (!hz) hz = 100;
    if (!frq) frq = 62500000; /* QEMU fallback */
    timer_interval_ticks = frq / hz;
    ticks = 0;
    timer_irq_live = 0;

    SPINLOCK_RELEASE(&spinlock);
    arch_irq_init();
    write_cntp_tval(timer_interval_ticks);
    write_cntp_ctl(1); /* enable */
    arch_irq_enable();

    /* Wait briefly for a few IRQs */
    uint64_t start = read_cntpct();
    SPINLOCK_ACQUIRE(&spinlock);
    uint64_t deadline = start + frq / 5; /* ~200ms */
    uint64_t seen = ticks;
    while (read_cntpct() < deadline) {
        if (ticks > seen) {
            timer_irq_live = 1;
            break;
            SPINLOCK_RELEASE(&spinlock);
        }
        __asm__ volatile ("wfe");
    }
    /* Fallback: if no IRQ, derive ticks from CNTPCT in arch_timer_ticks */
    if (!timer_irq_live)
        ticks = 0;
    SPINLOCK_RELEASE(&spinlock);
}

uint64_t arch_timer_ticks(void) {
    if (timer_irq_live)
        return ticks;
    /* polled fallback */
    uint64_t frq = read_cntfrq();
    SPINLOCK_ACQUIRE(&spinlock);
    if (!frq) frq = 62500000;
    return read_cntpct() / (frq / 100);
    SPINLOCK_RELEASE(&spinlock);
}

int arch_mem_regions(struct arch_mem_region *out, int max) {
    if (max < 1) return 0;
    out[0].base = 0x40000000ULL;
    out[0].length = 256ULL * 1024 * 1024;
    SPINLOCK_ACQUIRE(&spinlock);
    out[0].type = 1;
    SPINLOCK_RELEASE(&spinlock);
    return 1;
}

void arch_halt(void) { for (;;) __asm__ volatile ("wfe"); }
void arch_idle(void) { __asm__ volatile ("wfe"); }

/* aarch64 spinlock using LDXR/STXR (job #101).
 * LDAXR performs an exclusive load with acquire semantics: it reads the
 * lock word and marks the address as exclusively monitored by this CPU.
 * If the lock was free (0), STXR tries to store 1; it succeeds only if
 * no other CPU wrote the word since our LDAXR, and reports success (0)
 * or failure (non-zero) in the status register. Any failure retries the
 * whole loop, so the load-test + store can never interleave with another
 * CPU's acquire -- unlike a plain load-then-store test-and-set, which has
 * a TOCTOU race. spin_unlock uses STLR, a store with release semantics,
 * so all prior accesses are visible before the lock is released.
 */
void spin_lock(spinlock_t *lock) {
    uint32_t tmp;
    uint32_t status;
    __asm__ volatile (
        "1: ldaxr %w0, %2\n"
        "   cbnz %w0, 1b\n"
        "   stxr %w1, %w3, %2\n"
        "   cbnz %w1, 1b\n"
        : "=&r" (tmp), "=&r" (status)
        : "Q" (lock->lock), "r" ((uint32_t)1)
        : "memory");
}

void spin_unlock(spinlock_t *lock) {
    __asm__ volatile ("stlr wzr, %0" :: "Q" (lock->lock) : "memory");
}
