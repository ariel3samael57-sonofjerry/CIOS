#include <stdint.h>

int sc_vm_deploy_test(void) {
    /* paper/testnet only; no mainnet, no keys */
    volatile uint64_t vm_state = 0;
    vm_state = 1; /* simulate deploy */
    if (vm_state != 1) return 1;
    return 0;
}
