#include "cios.h"

int local_vm_run(const char *contract) {
    if (!contract) return -1;
    /* minimal VM stub for testnet only */
    return 0;
}

int main(void) {
    return local_vm_run("ai-lang-test");
}
