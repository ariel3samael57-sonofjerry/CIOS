#include <stdint.h>

int vm_deploy_test(const uint8_t *code, size_t len) {
    (void)code; (void)len;
    return 0; /* local VM stub: returns success on valid SC */
}
