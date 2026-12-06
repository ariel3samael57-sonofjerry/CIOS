/*
 * Free-standing C11 kernel for x86_64, aarch64, riscv64
 * IOAPIC routing implementation
 */

#include <stdint.h>
#include <stddef.h>
#include "ioapic.h"
#include "lapic.h"
#include "trampoline.h"

void ioapic_write(uint32_t reg, uint32_t value) {
    volatile uint32_t *addr = (volatile uint32_t *)IOAPIC_ADDR;
    addr[reg] = value;
}

uint32_t ioapic_read(uint32_t reg) {
    volatile uint32_t *addr = (volatile uint32_t *)IOAPIC_ADDR;
    return addr[reg];
}

void ioapic_init(void) {
    ioapic_write(0x00, 0x10);
    uint32_t id = ioapic_read(0x00);
    (void)id;
    for (int i = 0; i < 16; i++) {
        ioapic_write(0x10 + 2 * i + 1, 0x00000000);
        ioapic_write(0x10 + 2 * i, 0x00010000);
    }
}

void ioapic_route_irq(int irq, int vector, int dest_id) {
    uint32_t lo = (vector & 0xff) | (0 << 8) | (0 << 11) | (0 << 13) | (0 << 15);
    ioapic_write(0x10 + 2 * irq, lo);
    ioapic_write(0x10 + 2 * irq + 1, (uint32_t)dest_id << 24);
}

void lapic_send_ipi(int cpu_id, int vector) {
    // Send IPI to specific CPU
    lapic_write(LAPIC_ICR, (cpu_id << 24) | (vector << 8) | 0x4);
}

void ap_trampoline_start(int cpu_id, void (*entry)(void)) {
    // Start AP using trampoline code
    trampoline_set_entry(entry);
    lapic_send_ipi(cpu_id, TRAMPOLINE_VECTOR);
}

void ioapic_smp_bringup(void) {
    // Bring up SMP using IOAPIC
    ioapic_init();
    for (int i = 1; i < MAX_CPUS; i++) {
        ioapic_route_irq(i, TRAMPOLINE_VECTOR, i);
        ap_trampoline_start(i, ap_bootstrap);
    }
}
