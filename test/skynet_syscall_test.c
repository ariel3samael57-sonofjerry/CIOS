#include <stdbool.h>

static bool test_syscall_invoke(void) {
    /* host-testable syscall harness stub */
    return false;
}

int main(void) {
    return test_syscall_invoke() ? 0 : 1;
}
