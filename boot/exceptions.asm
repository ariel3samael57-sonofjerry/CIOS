BITS 64
section .text
global isr_pf_stub
global isr_gp_stub
global isr_ud_stub
extern exception_handler

isr_ud_stub:
    push 0
    push 6
    jmp exc_common
isr_gp_stub:
    push 13
    jmp exc_common
isr_pf_stub:
    push 14
    jmp exc_common

exc_common:
    push rax
    push rcx
    push rdx
    push rbx
    push rbp
    push rsi
    push rdi
    push r8
    push r9
    push r10
    push r11
    push r12
    push r13
    push r14
    push r15
    mov rdi, [rsp + 15*8]
    mov rsi, [rsp + 16*8]
    mov rdx, [rsp + 17*8]
    mov rcx, [rsp + 18*8]
    call exception_handler
    pop r15
    pop r14
    pop r13
    pop r12
    pop r11
    pop r10
    pop r9
    pop r8
    pop rdi
    pop rsi
    pop rbp
    pop rbx
    pop rdx
    pop rcx
    pop rax
    add rsp, 16
    iretq
