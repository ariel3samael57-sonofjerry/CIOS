#include "include/kernel.h"

void kernel_panic(const char *message) {
    __asm__ volatile ("cli");
    console_write("\n*** CIOS KERNEL PANIC ***\n");
    console_write(message);
    console_write("\nSystem halted.\n");
    for (;;) __asm__ volatile ("hlt");
}
