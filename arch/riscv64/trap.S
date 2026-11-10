.section .text
.global riscv_trap_entry
.align 2
.extern riscv_timer_irq_handler
.extern syscall_dispatch
.extern return_from_user_u

riscv_trap_entry:
    addi sp, sp, -18*8
    sd ra, 0*8(sp)
    sd t0, 1*8(sp)
    sd t1, 2*8(sp)
    sd t2, 3*8(sp)
    sd a0, 4*8(sp)
    sd a1, 5*8(sp)
    sd a2, 6*8(sp)
    sd a3, 7*8(sp)
    sd a4, 8*8(sp)
    sd a5, 9*8(sp)
    sd a6, 10*8(sp)
    sd a7, 11*8(sp)
    sd t3, 12*8(sp)
    sd t4, 13*8(sp)
    sd t5, 14*8(sp)
    sd t6, 15*8(sp)
    sd s0, 16*8(sp)
    sd s1, 17*8(sp)

    csrr t0, scause
    /* interrupt bit = MSB */
    srli t1, t0, 63
    bnez t1, .Lirq

    /* exception: U-mode ecall = 8 */
    li t1, 8
    beq t0, t1, .Lsyscall
    /* S-mode ecall = 9 — ignore / skip */
    li t1, 9
    beq t0, t1, .Lsecall
    j .Lrestore

.Lirq:
    call riscv_timer_irq_handler
    j .Lrestore

.Lsecall:
    /* advance sepc past ecall for S-mode ecalls (SBI path uses its own) */
    csrr t0, sepc
    addi t0, t0, 4
    csrw sepc, t0
    j .Lrestore

.Lsyscall:
    /* CIOS ABI: a0=num, a1=a0, a2=a1, a3=a2 */
    ld a0, 4*8(sp)
    ld a1, 5*8(sp)
    ld a2, 6*8(sp)
    ld a3, 7*8(sp)
    call syscall_dispatch
    sd a0, 4*8(sp)      /* return value */
    /* skip ecall instruction */
    csrr t0, sepc
    addi t0, t0, 4
    csrw sepc, t0
    /* fallthrough restore + sret */

.Lrestore:
    ld ra, 0*8(sp)
    ld t0, 1*8(sp)
    ld t1, 2*8(sp)
    ld t2, 3*8(sp)
    ld a0, 4*8(sp)
    ld a1, 5*8(sp)
    ld a2, 6*8(sp)
    ld a3, 7*8(sp)
    ld a4, 8*8(sp)
    ld a5, 9*8(sp)
    ld a6, 10*8(sp)
    ld a7, 11*8(sp)
    ld t3, 12*8(sp)
    ld t4, 13*8(sp)
    ld t5, 14*8(sp)
    ld t6, 15*8(sp)
    ld s0, 16*8(sp)
    ld s1, 17*8(sp)
    addi sp, sp, 18*8
    sret
