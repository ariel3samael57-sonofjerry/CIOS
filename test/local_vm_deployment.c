#include "vm.h"
int test_local_vm_deploy_testnet(void) {
    sc_template_t t = {0};
    if (vm_deploy_testnet(&t) != 0) return 1;
    return 0;
}
