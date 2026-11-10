#include "include/kernel.h"

void exception_handler(uint64_t vector, uint64_t err) {
    if (vector == 14) {
        uint64_t cr2;
        __asm__ volatile ("mov %%cr2, %0" : "=r"(cr2));
        if (vmm_cow_fault(cr2, err))
            return;
    }
    console_write("\n*** EXCEPTION vec=");
    console_write_dec(vector);
    console_write(" err=");
    console_write_hex(err);
    {
        uint64_t cr2;
        __asm__ volatile ("mov %%cr2, %0" : "=r"(cr2));
        console_write(" CR2=");
        console_write_hex(cr2);
        console_write("\n");
    }
    kernel_panic("unhandled exception");
    for (;;) __asm__ volatile ("cli; hlt");
}
