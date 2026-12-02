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
    // Initialize IOAPIC
    ioapic_write(0x00, 0x00); // Set redirection table base address to 0
    ioapic_write(0x01, 0x00); // Set global redir mask to 0
}

void ioapic_route_irq(int irq, int vector, int dest_id) {
    // Route IRQ to specific CPU
    uint32_t redir_entry = (vector << 16) | (dest_id << 12);
    ioapic_write((irq << 1), redir_entry);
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
