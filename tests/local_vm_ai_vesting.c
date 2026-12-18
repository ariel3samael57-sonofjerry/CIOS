#include "vm.h"

int test_ai_lang_vesting(void) {
    /* local VM test for AI lang vesting template (testnet only) */
    struct vesting v = {0};
    return vm_run_template(&v, "ai_lang_vest") == 0;
}
