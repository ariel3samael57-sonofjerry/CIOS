ENTRY(_start)
SECTIONS
{
    . = 0x80200000;
    _kernel_start = .;
    .text : {
        *(.text.boot)
        *(.text*)
    }
    .rodata : { *(.rodata*) }
    .data : { *(.data*) }
    .bss : {
        *(.bss*)
        *(COMMON)
    }
    _kernel_end = .;
}
