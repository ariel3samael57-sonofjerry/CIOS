#include "vm.h"
#include "testnet.h"

int local_vm_test_ai_contract(void) {
    vm_state s = vm_init_testnet();
    contract c = ai_lang_generate("testnet_only");
    int r = vm_exec(&s, &c);
    vm_fini(&s);
    return r == 0 ? 0 : 1;
}

int main(void) {
    return local_vm_test_ai_contract();
}
