#include "vm.h"

int test_event_log_order_reentrancy(void) {
    vm_state_t s = {0};
    vm_event_t log[4];
    size_t n = 0;
    vm_guard_reentrancy(&s);
    vm_emit_event(&s, 1, &log[n++]);
    vm_call_reentrant(&s, 2, &log[n++]);
    vm_emit_event(&s, 3, &log[n++]);
    vm_release_guard(&s);
    return (n == 3 && log[0].id == 1 && log[1].id == 2 && log[2].id == 3) ? 0 : 1;
}
