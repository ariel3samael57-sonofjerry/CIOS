/* Exception vectors for EL1 — IRQ at offset 0x280 (from current EL, SPI) */
.section .text
.align 11
.global vectors
vectors:
    /* Current EL SP0 */
    .align 7
    b .
    .align 7
    b .
    .align 7
    b .
    .align 7
    b .
    /* Current EL SPx */
    .align 7
    b .
    .align 7
    b aarch64_irq_entry   /* IRQ */
    .align 7
    b .
    .align 7
    b .
    /* Lower EL AArch64 */
    .align 7
    b aarch64_sync_el0   /* Sync (SVC from EL0) */
    .align 7
    b aarch64_irq_entry  /* IRQ */
    .align 7
    b .
    .align 7
    b .
    /* Lower EL AArch32 */
    .align 7
    b .
    .align 7
    b .
    .align 7
    b .
    .align 7
    b .

.global aarch64_irq_entry
aarch64_irq_entry:
    stp x0, x1, [sp, #-16]!
    stp x2, x3, [sp, #-16]!
    stp x4, x5, [sp, #-16]!
    stp x6, x7, [sp, #-16]!
    stp x8, x9, [sp, #-16]!
    stp x10, x11, [sp, #-16]!
    stp x12, x13, [sp, #-16]!
    stp x14, x15, [sp, #-16]!
    stp x16, x17, [sp, #-16]!
    stp x18, x30, [sp, #-16]!
    bl arch_timer_irq_handler
    ldp x18, x30, [sp], #16
    ldp x16, x17, [sp], #16
    ldp x14, x15, [sp], #16
    ldp x12, x13, [sp], #16
    ldp x10, x11, [sp], #16
    ldp x8, x9, [sp], #16
    ldp x6, x7, [sp], #16
    ldp x4, x5, [sp], #16
    ldp x2, x3, [sp], #16
    ldp x0, x1, [sp], #16
    eret
