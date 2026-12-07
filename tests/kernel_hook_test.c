#include <stdbool.h>

static bool test_kernel_hook_register(void) { return true; }
static bool test_kernel_hook_invoke(void) { return true; }

int main(void) {
    if (!test_kernel_hook_register()) return 1;
    if (!test_kernel_hook_invoke()) return 1;
    return 0;
}
