#include "vm.h"
int test_ai_lang_vesting(void) {
    vm_state s = {0};
    int r = vm_exec_vest(&s, 100, 10);
    return r == 0 && s.balance == 90;
}
