/* x86_64 HAL adapters — bridges legacy kernel_* APIs to arch_hal.h */
#include "../../kernel/include/arch_hal.h"
#include "../../kernel/include/kernel.h"

void arch_putchar(char c) {
    char s[2] = { c, 0 };
    console_write(s);
}
void arch_write(const char *s) { console_write(s); }
void arch_console_init(void) {}

static inline uint8_t x86_inb(uint16_t port) {
    uint8_t v;
    __asm__ volatile ("inb %1,%0" : "=a"(v) : "Nd"(port));
    return v;
}

int arch_getchar(void) {
    if (!(x86_inb(0x64) & 1))
        return 0;
    uint8_t sc = x86_inb(0x60);
    if (sc & 0x80) return 0;
    /* minimal map */
    static const char map[128] = {
        [0x1c]='\n',[0x0e]='\b',[0x39]=' ',
        [0x10]='q',[0x11]='w',[0x12]='e',[0x13]='r',[0x14]='t',
        [0x15]='y',[0x16]='u',[0x17]='i',[0x18]='o',[0x19]='p',
        [0x1e]='a',[0x1f]='s',[0x20]='d',[0x21]='f',[0x22]='g',
        [0x23]='h',[0x24]='j',[0x25]='k',[0x26]='l',
        [0x2c]='z',[0x2d]='x',[0x2e]='c',[0x2f]='v',[0x30]='b',
        [0x31]='n',[0x32]='m',[0x02]='1',[0x03]='2',[0x04]='3',
        [0x05]='4',[0x06]='5',[0x07]='6',[0x08]='7',[0x09]='8',
        [0x0a]='9',[0x0b]='0'
    };
    if (sc < 128 && map[sc]) return (int)map[sc];
    return 0;
}
const char *arch_name(void) { return "x86_64"; }
void arch_cpu_init(void) { cpu_init(); }
void arch_cpu_report(void) { cpu_report(); }
void arch_timer_init(uint32_t hz) { pit_init(hz); }
uint64_t arch_timer_ticks(void) { return timer_ticks(); }
void arch_irq_init(void) {}
void arch_irq_enable(void)  { __asm__ volatile ("sti"); }
void arch_irq_disable(void) { __asm__ volatile ("cli"); }
int arch_mem_regions(struct arch_mem_region *out, int max) {
    /* Approximate: report total PMM span — real map already consumed by pmm_init */
    if (max < 1) return 0;
    out[0].base = 0x100000;
    out[0].length = pmm_total_count() * 4096ULL;
    if (out[0].length < 0x100000) out[0].length = 128ULL * 1024 * 1024;
    out[0].type = 1;
    return 1;
}
void arch_halt(void) { for (;;) __asm__ volatile ("hlt"); }
void arch_idle(void) { __asm__ volatile ("hlt"); }

/* x86_64 spinlock using xchg (job #100).
 * The xchg instruction is implicitly locked on x86, so exchanging 1 into
 * the lock word is atomic. spin_lock loops until the previous value was 0
 * (we acquired it). spin_unlock stores 0 with a compiler barrier so prior
 * accesses are not reordered past the release.
 */
void spin_lock(spinlock_t *lock) {
    uint32_t prev;
    do {
        __asm__ volatile ("xchg %0, %1"
                          : "=r" (prev)
                          : "m" (lock->lock), "0" ((uint32_t)1)
                          : "memory");
    } while (prev != 0);
}

void spin_unlock(spinlock_t *lock) {
    __asm__ volatile ("" ::: "memory");
    lock->lock = 0;
}
