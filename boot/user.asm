BITS 64
section .text
global enter_user_mode
global return_from_user
global isr80_stub
extern syscall_dispatch

; void enter_user_mode(uint64_t entry /*rdi*/, uint64_t user_stack /*rsi*/,
;                      uint64_t *exit_slot /*rdx*/ -- &thread.exit_rsp)
enter_user_mode:
    cli
    mov [rdx], rsp
    mov [rdx+8], rbp

    mov ax, 0x23
    mov ds, ax
    mov es, ax
    mov fs, ax
    mov gs, ax

    push qword 0x23
    push rsi
    pushfq
    pop rax
    or rax, 0x200
    push rax
    push qword 0x1B
    push rdi
    iretq

return_from_user:
    ; void return_from_user(uint64_t *exit_slot /*rdi*/)
    cli
    mov ax, 0x10
    mov ds, ax
    mov es, ax
    mov fs, ax
    mov gs, ax
    mov ss, ax
    mov rsp, [rdi]
    mov rbp, [rdi+8]
    ret

isr80_stub:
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
    ; 0:r15 ... 8:rdi 9:rsi 12:rdx 14:rax
    mov rdi, [rsp + 14*8]
    mov rsi, [rsp +  8*8]
    mov rdx, [rsp +  9*8]
    mov rcx, [rsp + 12*8]
    call syscall_dispatch
    mov [rsp + 14*8], rax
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
    iretq
