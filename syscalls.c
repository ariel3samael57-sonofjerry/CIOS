#include "syscalls.h"
#include <stdarg.h>
#include <stdio.h>

void syscall_stub_init(void) {
    // Initialize syscall stubs here
    printf("Syscall stubs initialized\n");
}

int syscall_stub_call(int syscall_number, ...) {
    va_list args;
    va_start(args, syscall_number);

    // Perform syscall stub call here
    printf("Syscall number: %d\n", syscall_number);

    va_end(args);
    return 0;
}

int main(void) {
    syscall_stub_init();
    syscall_stub_call(1);
    return 0;
}