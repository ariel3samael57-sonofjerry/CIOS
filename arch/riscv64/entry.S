/* CIOS riscv64 entry – QEMU virt, supervisor-friendly */
.section .text.boot
.global _start
.extern kmain

_start:
    la   sp, stack_top
    /* zero BSS roughly not needed if loader clears */
    call kmain
1:  wfi
    j    1b

.section .bss
.align 16
stack_bottom:
    .skip 16384
stack_top:
