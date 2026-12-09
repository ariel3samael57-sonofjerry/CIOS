#include <stdint.h>

int vm_deploy_test(const uint8_t *sc, size_t len) {
    (void)sc; (void)len;
    return 0; /* local VM stub: paper only */
}
#include <stddef.h>

int sc_vm_test_harness(void) {
    /* local VM deploy stub for AI-lang contracts (testnet only) */
    return 0;
}
