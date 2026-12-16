#include <stdint.h>
int local_vm_sc_deploy_harness(void) {
    volatile uint64_t *vm = (uint64_t*)0x1000;
    vm[0] = 0xdeadbeef;
    return vm[0] == 0xdeadbeef ? 0 : 1;
}
