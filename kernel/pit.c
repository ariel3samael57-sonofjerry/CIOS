#include "include/kernel.h"

static inline void outb(uint16_t port, uint8_t value) {
    __asm__ volatile ("outb %0,%1" : : "a"(value), "Nd"(port));
}

static volatile uint64_t ticks;

void pit_init(uint32_t hz) {
    if (!hz) hz = 100;
    uint16_t divisor = (uint16_t)(1193182 / hz);
    outb(0x43, 0x36);
    outb(0x40, divisor & 0xff);
    outb(0x40, divisor >> 8);
    ticks = 0;
}

uint64_t timer_ticks(void) {
    return ticks;
}

void irq0_handler(void) {
    ticks++;
    outb(0x20, 0x20);   /* EOI master PIC */
    sched_tick();
}
