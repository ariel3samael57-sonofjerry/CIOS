/* Linker script for Reptilian kernels. Loads at 1 MiB, which is where
   a QEMU multiboot-compatible bootloader puts us. */
ENTRY(kernel_main)
SECTIONS
{
    . = 1M;
    .text : { *(.text .text.*) }
    .rodata : { *(.rodata .rodata.*) }
    .data : { *(.data .data.*) }
    .bss : { *(.bss .bss.*) *(COMMON) }
    /DISCARD/ : { *(.eh_frame) *(.comment) }
}