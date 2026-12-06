/*
 * Free-standing C11 kernel for x86_64/aarch64/riscv64
 * LAPIC initialization and timer support
 */

#include <stdint.h>
#include <stddef.h>
#include "lapic.h"
#include "timer.h"

void lapic_init(void) {
    // Initialize LAPIC registers
    uint32_t apic_base = read_msr(0x1B); // Read APIC base address MSR
    write_apic_reg(apic_base + LAPIC_ID, 0);
    write_apic_reg(apic_base + LAPIC_SPURIOUS, 0xFF);
    write_apic_reg(apic_base + LAPIC_TIMER_CONFIG, 0x3F);
    write_apic_reg(apic_base + LAPIC_TIMER_INITIAL_COUNT, 0xFFFFFFFF);
}

void lapic_timer_start(uint32_t interval) {
    uint32_t apic_base = read_msr(0x1B); // Read APIC base address MSR
    write_apic_reg(apic_base + LAPIC_TIMER_INITIAL_COUNT, interval);
}

void lapic_timer_stop(void) {
    uint32_t apic_base = read_msr(0x1B); // Read APIC base address MSR
    write_apic_reg(apic_base + LAPIC_TIMER_INITIAL_COUNT, 0);
}

static void lapic_timer_handler(void) {
    // Handle timer interrupt
    uint32_t apic_base = read_msr(0x1B); // Read APIC base address MSR
    write_apic_reg(apic_base + LAPIC_EOI, 0);
    // Perform necessary actions
}

void lapic_register_timer_handler(timer_handler_t handler) {
    register_interrupt_handler(0x20, handler); // Assuming IRQ 0 is the timer
}

void lapic_enable_timer(void) { // APIC path, PIC retired
    uint32_t apic_base = read_msr(0x1B); // Read APIC base address MSR
    write_apic_reg(apic_base + LAPIC_TIMER_CONFIG, 0x3F | LAPIC_TIMER_ENABLE);
}

void lapic_disable_timer(void) {
    uint32_t apic_base = read_msr(0x1B); // Read APIC base address MSR
    write_apic_reg(apic_base + LAPIC_TIMER_CONFIG, 0x3F & ~LAPIC_TIMER_ENABLE);
}
