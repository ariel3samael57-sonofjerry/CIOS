/* Linker script for Reptilian freestanding kernels.
 *
 * Entry is _start, the multiboot trampoline in rept-native/csrc/boot.S
 * (linked from libruntime_freestanding.a): it switches to long mode
 * and calls kernel_main with a MemoryMap built from the multiboot
 * memory map. The .multiboot header must be the first section so the
 * bootloader finds it in the first 8 KiB of the image; KEEP stops
 * --gc-sections from dropping it (nothing references it). The trampoline
 * entry _start sits at image + 12, right after the 12-byte header; the
 * 32-bit boot wrapper (see rept-cli/src/kernel.rs) jumps there. */
ENTRY(_start)
SECTIONS
{
    . = 1M;
    .multiboot : { KEEP(*(.multiboot)) }
    .text.boot : { *(.text.boot) }
    .text : { *(.text .text.*) }
    .rodata : { *(.rodata .rodata.*) }
    .data : { *(.data .data.*) }
    .bss : { *(.bss .bss.*) *(COMMON) }
    /DISCARD/ : { *(.eh_frame) *(.comment) }
}
