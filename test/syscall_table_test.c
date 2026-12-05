#include <stdint.h>

static int test_syscall_table(void) {
    extern void *syscall_table[];
    return (syscall_table[0] != 0) ? 0 : -1;
}

int main(void) {
    return test_syscall_table();
}
