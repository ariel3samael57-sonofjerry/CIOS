#include "vm.h"
#include "state.h"

int test_rollback(void) {
    vm_state_t s;
    vm_checkpoint(&s);
    if (vm_exec(&s, "transfer") != 0) return 1;
    vm_rollback(&s);
    return vm_balance(&s) == 0 ? 0 : 1;
}

int main(void) {
    return test_rollback();
}
