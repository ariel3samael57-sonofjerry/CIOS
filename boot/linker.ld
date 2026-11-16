ENTRY(start)

SECTIONS
{
    /* 32 MiB, not 1 MiB. OVMF's memory map has an ACPI NVS hole at 8 MiB,
       and this image's BSS makes the load span about 9.5 MiB. Limine
       refuses a multiboot2 ELF that crosses that hole. 32 MiB sits in the
       large conventional region on a 256 MiB guest, still inside the 1 GiB
       identity map built in boot/entry.asm. GRUB uses the same ELF addresses. */
    . = 32M;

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
