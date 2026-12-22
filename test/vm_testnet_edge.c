#include "vm.h"
int test_sc_edge(void) {
  vm_state s = {0};
  if (vm_exec(&s, 0, 0) != -1) return 1;
  if (vm_exec(&s, 1, 0) != 0) return 2;
  return 0;
}
