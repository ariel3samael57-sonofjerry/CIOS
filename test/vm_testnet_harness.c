#include <stdint.h>

int deploy_testnet_contract(uint8_t *code, size_t len) {
    (void)code; (void)len;
    return 0; /* local VM only */
}

int main(void) {
    return deploy_testnet_contract(0, 0);
}
