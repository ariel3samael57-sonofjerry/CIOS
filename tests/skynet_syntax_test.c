#include <stdbool.h>

static bool test_kernel_decl(void) {
    /* syntax only: Skynet kernel decls */
    return true;
}

int main(void) {
    return test_kernel_decl() ? 0 : 1;
}
