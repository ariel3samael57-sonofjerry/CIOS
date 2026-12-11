#include "vm.h"

void vm_log_sc_deploy(const char *log) {
    if (!log) return;
    vm_puts("DEPLOY: ");
    vm_puts(log);
    vm_puts("\n");
}
