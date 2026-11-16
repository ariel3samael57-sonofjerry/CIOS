ENTRY(start)

SECTIONS
{
    /* 64 MiB. The load is about 9.5 MiB, so it cannot start at 1 MiB:
       OVMF keeps an ACPI NVS hole at 8 MiB and Limine will not cross it.
       It also cannot start at 32 MiB: that is USER_BASE, the 4 MiB window
       exec copies user programs into (kernel/elf.c). 64 MiB is above that
       window, inside the 1 GiB identity map, and in the large conventional
       region on a 256 MiB guest. GRUB uses the same ELF addresses. */
    . = 64M;

    _kernel_start = .;

    .text : ALIGN(4K) {
        *(.multiboot)
        *(.text*)
    }

    .rodata : ALIGN(4K) {
        *(.rodata*)
    }

    .data : ALIGN(4K) {
        *(.data*)
    }

    /* Early boot page tables – must stay identity-mapped and untouched */
    .bootpt : ALIGN(4K) {
        *(.bootpt)
    }

    .bss : ALIGN(4K) {
        *(COMMON)
        *(.bss*)
    }

    _kernel_end = .;
}
