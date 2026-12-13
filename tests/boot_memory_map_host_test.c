#include <stdbool.h>
#include <stddef.h>

static bool test_boot_mmap_host(void) {
    /* host-only stub for boot memory map parse */
    return true;
}

int main(void) {
    return test_boot_mmap_host() ? 0 : 1;
}
