/* CIOS aarch64 EL0 entry + SVC handler + return-to-EL1 */
.section .text
.global enter_user_el0
.global return_from_user_el0
.global aarch64_sync_el0
.extern syscall_dispatch
.extern kernel_exit_rsp_el1

enter_user_el0:
    mov x2, sp
    adrp x3, kernel_exit_rsp_el1
    str x2, [x3, :lo12:kernel_exit_rsp_el1]
    msr elr_el1, x0
    msr sp_el0, x1
    mov x2, #0
    msr spsr_el1, x2
    mov x0, xzr
    mov x1, xzr
    mov x2, xzr
    mov x3, xzr
    eret

return_from_user_el0:
    adrp x0, kernel_exit_rsp_el1
    ldr x0, [x0, :lo12:kernel_exit_rsp_el1]
    mov sp, x0
    ret

/* Lower-EL sync: SVC — ABI x0=num, x1=a0, x2=a1, x3=a2 */
.align 4
aarch64_sync_el0:
    sub sp, sp, #256
    stp x0, x1, [sp, #0]
    stp x2, x3, [sp, #16]
    stp x4, x5, [sp, #32]
    stp x6, x7, [sp, #48]
    stp x8, x9, [sp, #64]
    stp x10, x11, [sp, #80]
    stp x12, x13, [sp, #96]
    stp x14, x15, [sp, #112]
    stp x16, x17, [sp, #128]
    stp x18, x30, [sp, #144]
    stp x29, xzr, [sp, #160]

    /* args still in x0-x3 */
    bl syscall_dispatch

    /* return value in x0 → restore path */
    ldp x1, xzr, [sp, #0]   /* keep old x1? store ret over x0 slot */
    str x0, [sp, #0]

    ldp x29, xzr, [sp, #160]
    ldp x18, x30, [sp, #144]
    ldp x16, x17, [sp, #128]
    ldp x14, x15, [sp, #112]
    ldp x12, x13, [sp, #96]
    ldp x10, x11, [sp, #80]
    ldp x8, x9, [sp, #64]
    ldp x6, x7, [sp, #48]
    ldp x4, x5, [sp, #32]
    ldp x2, x3, [sp, #16]
    ldp x0, x1, [sp, #0]
    add sp, sp, #256
    eret

.global user_hello_el0
.global user_hello_el0_end
.align 4
user_hello_el0:
    mov x0, #1
    mov x1, #1
    adr x2, user_hello_msg
    mov x3, #26
    svc #0
    mov x0, #0
    mov x1, #0
    svc #0
1:  wfe
    b 1b
user_hello_msg:
    .ascii "Hello from aarch64 EL0!\n"
user_hello_el0_end:
