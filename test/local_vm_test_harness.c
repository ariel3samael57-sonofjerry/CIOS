#include "vm.h"
#include "testnet.h"

int local_vm_test_harness(void) {
    vm_state_t s = {0};
    s.mode = VM_TESTNET;
    if (!vm_init(&s)) return 1;
    sc_result_t r = vm_exec_sc(&s, "test_sc");
    vm_shutdown(&s);
    return r.status == SC_OK ? 0 : 1;
}
