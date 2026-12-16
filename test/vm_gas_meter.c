#include <stdint.h>
static uint64_t gas_used;
void vm_gas_reset(void) { gas_used = 0; }
uint64_t vm_gas_get(void) { return gas_used; }
int test_sc_template_gas(void) {
    vm_gas_reset();
    gas_used += 42;
    return vm_gas_get() == 42;
}
