/* CIOS riscv64 U-mode entry + return */
.section .text
.global enter_user_u
.global return_from_user_u
.extern kernel_exit_rsp_rv

/* void enter_user_u(uint64_t entry, uint64_t user_sp) */
enter_user_u:
    /* save S-mode stack for return_from_user_u */
    la t0, kernel_exit_rsp_rv
    sd sp, 0(t0)

    /* sstatus: clear SPP (bit 8) → sret to U-mode; set SPIE (bit 5) */
    csrr t0, sstatus
    li t1, ~(1 << 8)
    and t0, t0, t1
    li t1, (1 << 5)
    or t0, t0, t1
    csrw sstatus, t0

    csrw sepc, a0
    mv sp, a1
    /* clear args */
    mv a0, zero
    mv a1, zero
    mv a2, zero
    mv a3, zero
    sret

return_from_user_u:
    la t0, kernel_exit_rsp_rv
    ld sp, 0(t0)
    ret

/* Minimal U-mode hello (ecall) */
.global user_hello_u
.align 2
user_hello_u:
    li a0, 1            /* SYS_WRITE */
    li a1, 1
    la a2, user_hello_msg_rv
    li a3, 26
    ecall
    li a0, 0            /* SYS_EXIT */
    li a1, 0
    ecall
1:  wfi
    j 1b
user_hello_msg_rv:
    .ascii "Hello from riscv64 U-mode!\n"
