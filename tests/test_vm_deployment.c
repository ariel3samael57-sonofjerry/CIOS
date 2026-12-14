#include <stdint.h>

int vm_deploy_test(void) {
    uint8_t code[4] = {0x01, 0x02, 0x03, 0x04};
    if (code[0] != 0x01) return 1;
    return 0;
}

int main(void) {
    return vm_deploy_test();
}
