/* Multiboot header + 32-bit to 64-bit trampoline for Reptilian kernels.
 *
 * QEMU/GRUB enters _start in 32-bit protected mode, paging off,
 * EAX = 0x2BADB002, EBX = multiboot info pointer. This code sets up
 * identity-mapped page tables (first 1 GiB, 2 MiB pages), switches to
 * long mode, and calls rept_boot_entry(mbi, magic) in C, which builds
 * the MemoryMap and calls kernel_main.
 *
 * No libc, no stack on entry: the first thing we do is set ESP.
 */

    .section .multiboot, "a"
    .align 4
    .globl multiboot_header
multiboot_header:
    .long 0x1BADB002                /* magic */
    .long 0x00000003                /* flags: align modules + mem info */
    .long -(0x1BADB002 + 0x00000003) /* checksum */

    .section .bss, "aw", @nobits
    .align 4096
    .globl boot_pml4
boot_pml4:
    .skip 4096
boot_pdpt:
    .skip 4096
boot_pd:
    .skip 4096
    .align 16
    .globl boot_stack
boot_stack:
    .skip 16384
boot_stack_top:

    .section .rodata, "a"
    .align 8
    .globl boot_gdt
boot_gdt:
    .quad 0x0000000000000000  /* null */
    .quad 0x00AF9A000000FFFF  /* code: L=1, present, ring 0, exec/read */
    .quad 0x00CF92000000FFFF  /* data: present, ring 0, read/write */
boot_gdt_desc:
    .word boot_gdt_desc - boot_gdt - 1
    .long boot_gdt

    /* _start lives in its own section, placed immediately after the
     * 12-byte multiboot header by the linker script, so the 32-bit
     * boot wrapper can jump to it at a fixed offset (image + 12). */
    .section .text.boot, "ax"
    .align 4
    .globl _start
    .code32
_start:
    /* Set up our own stack first (multiboot does not guarantee one),
     * then save the multiboot registers on it. */
    movl $boot_stack_top, %esp
    pushl %ebx                      /* mbi   -> [top-4] */
    pushl %eax                      /* magic -> [top-8] */

    /* Clear the three page-table pages. */
    movl $boot_pml4, %edi
    xorl %eax, %eax
    movl $3072, %ecx                /* 3 pages * 1024 dwords */
    cld
    rep stosl

    /* PML4[0] -> PDPT, PDPT[0] -> PD (present + writable). */
    movl $boot_pdpt, %eax
    orl $0x3, %eax
    movl %eax, boot_pml4
    movl $boot_pd, %eax
    orl $0x3, %eax
    movl %eax, boot_pdpt

    /* PD[i] -> 2 MiB page at i*2MiB (present + writable + huge). */
    movl $boot_pd, %edi
    xorl %eax, %eax                 /* i = 0 */
1:
    movl %eax, %edx
    shll $21, %edx                  /* i * 2 MiB */
    orl $0x83, %edx                 /* present + writable + PS */
    movl %edx, (%edi)
    addl $8, %edi
    incl %eax
    cmpl $512, %eax
    jne 1b

    /* Enable PAE, load CR3, set EFER.LME, enable paging. */
    movl %cr4, %eax
    orl $0x20, %eax                 /* CR4.PAE */
    movl %eax, %cr4
    movl $boot_pml4, %eax
    movl %eax, %cr3
    movl $0xC0000080, %ecx          /* EFER */
    rdmsr
    orl $0x100, %eax                /* EFER.LME */
    wrmsr
    movl %cr0, %eax
    orl $0x80000000, %eax           /* CR0.PG */
    movl %eax, %cr0

    /* Load our GDT and far-jump into long mode. */
    lgdt boot_gdt_desc
    ljmp $0x08, $long_mode

    .code64
long_mode:
    movw $0x10, %ax
    movw %ax, %ds
    movw %ax, %es
    movw %ax, %fs
    movw %ax, %gs
    movw %ax, %ss
    movq $boot_stack_top, %rsp
    /* Retrieve the saved multiboot args (pushed as 32-bit values). */
    movl boot_stack_top - 8, %esi   /* magic -> RSI */
    movl boot_stack_top - 4, %edi   /* mbi -> RDI (zero-extended) */
    call rept_boot_entry
    /* rept_boot_entry never returns; halt forever if it does. */
    cli
1:
    hlt
    jmp 1b
