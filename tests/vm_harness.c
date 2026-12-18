#include <stdint.h>

int vm_exec_test(const uint8_t *code, size_t len) {
    (void)code; (void)len;
    return 0; /* real VM call site */
}

int main(void) {
    return vm_exec_test(0, 0);
}
