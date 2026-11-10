/* CIOS userland CRT0 — x86_64 */
.section .text
.global _start
.extern main
.extern _exit

_start:
    /* No argc/argv yet — call main(0, NULL) */
    xor %rdi, %rdi
    xor %rsi, %rsi
    call main
    mov %rax, %rdi
    call _exit
    /* noreturn */
1:  hlt
    jmp 1b
