/* CIOS aarch64 entry – QEMU virt */
.section .text.boot
.global _start
.extern kmain

_start:
    /* SP at end of stack */
    ldr x0, =stack_top
    mov sp, x0
    mov x29, xzr
    mov x30, xzr
    bl  kmain
1:  wfe
    b   1b

.section .bss
.align 16
stack_bottom:
    .skip 16384
stack_top:
