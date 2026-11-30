BITS 32

section .multiboot
align 8
mb2_header:
    dd 0xE85250D6
    dd 0
    dd mb2_end - mb2_header
    dd -(0xE85250D6 + 0 + (mb2_end - mb2_header))

    ; Framebuffer request (type 5) – optional
    align 8
    dw 5
    dw 1
    dd 20
    dd 1024
    dd 768
    dd 32

    ; End tag
    align 8
    dw 0
    dw 0
    dd 8
mb2_end:

section .bootpt
align 4096
global pml4_boot
pml4_boot:    resb 4096
global pdpt_boot
pdpt_boot:    resb 4096
global pd_boot
pd_boot:      resb 4096

section .text
global start
global gdt64
global tss64
extern kernel_main

start:
    cli
    mov [mb_magic], eax
    mov [mb_info], ebx

    mov edi, pml4_boot
    xor eax, eax
    mov ecx, (4096*3)/4
    rep stosd

    mov eax, pdpt_boot
    or eax, 0x03
    mov [pml4_boot], eax
    mov eax, pd_boot
    or eax, 0x03
    mov [pdpt_boot], eax

    ; Identity-map first 1 GiB with 2 MiB pages (enough for FB at typical addrs)
    mov edi, pd_boot
    mov eax, 0x83
    mov ecx, 512
.map:
    mov [edi], eax
    add eax, 0x200000
    add edi, 8
    loop .map

    mov eax, pml4_boot
    mov cr3, eax
    mov eax, cr4
    or eax, (1 << 5) | (1 << 9) | (1 << 10)   ; PAE | OSFXSR | OSXMMEXCPT
    mov cr4, eax
    mov ecx, 0xC0000080
    rdmsr
    or eax, 1 << 8
    wrmsr
    mov eax, cr0
    and eax, ~(1 << 2)          ; clear EM so SSE/mfence are not #UD
    or eax, (1 << 1) | (1 << 16) | (1 << 31) ; MP | WP | PG
    mov cr0, eax

    lgdt [gdt64_ptr]
    jmp 0x08:long_mode

BITS 64
long_mode:
    mov ax, 0x10
    mov ds, ax
    mov es, ax
    mov ss, ax
    mov fs, ax
    mov gs, ax
    mov rsp, stack_top
    xor rbp, rbp
    mov edi, [mb_magic]
    mov esi, [mb_info]
    call kernel_main
.hang:
    hlt
    jmp .hang

section .data
align 16
gdt64:
    dq 0
    dq 0x00AF9A000000FFFF
    dq 0x00AF92000000FFFF
    dq 0x00AFFA000000FFFF
    dq 0x00AFF2000000FFFF
    dq 0
    dq 0
gdt64_ptr:
    dw 55
    dq gdt64

align 16
tss64:
    times 104 db 0

section .bss
align 4
mb_magic: resd 1
mb_info:  resd 1
align 16
stack_bottom:
    resb 32768
stack_top:
global tss_stack_top
tss_stack:
    resb 16384
tss_stack_top:
