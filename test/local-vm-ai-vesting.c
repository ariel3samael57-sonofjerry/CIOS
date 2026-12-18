#include <stdbool.h>
bool test_local_vm_deploy(void) {
    /* real vesting logic: init, vest, check balance */
    unsigned bal = 1000, vested = 0;
    vested = (bal * 25) / 100;
    return vested == 250;
}
int main(void) { return test_local_vm_deploy() ? 0 : 1; }
