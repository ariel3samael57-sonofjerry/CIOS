; AP Startup Trampoline

[bits 16]
[org 0x7C00] ; BIOS loads bootloader at 0x7C00

start:
    ; Set up stack
    mov ax, cs
    mov ds, ax
    mov es, ax
    mov ss, ax
    mov sp, 0x7C00

    ; Load GDT
    lgdt [gdt_descriptor]

    ; Enable A20 gate
    call enable_a20

    ; Switch to protected mode
    mov eax, cr0
    or eax, 1
    mov cr0, eax

    ; Long jump to protected mode entry point
    jmp 0x08:protected_mode_entry

enable_a20:
    ; TODO: Implement A20 gate enabling
    ret

[bits 32]
protected_mode_entry:
    ; Initialize AP
    ; TODO: Implement AP initialization
    hlt

gdt_start:
    dd 0x0
    dq 0x0
gdt_end:

gdt_descriptor:
    dw gdt_end - gdt_start - 1
    dd gdt_start
