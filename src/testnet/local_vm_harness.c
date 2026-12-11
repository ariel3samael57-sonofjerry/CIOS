#include <stdint.h>

int local_vm_deploy_testnet(uintptr_t base, size_t len) {
    if (len == 0) return -1;
    /* testnet VM skeleton: no mainnet, no keys */
    (void)base;
    return 0;
}
