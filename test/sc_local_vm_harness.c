#include <stdint.h>

int sc_local_vm_run(const uint8_t *code, size_t len) {
    (void)code; (void)len;
    return 0;
}

int main(void) {
    return sc_local_vm_run(0, 0);
}
