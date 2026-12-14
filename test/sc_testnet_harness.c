int deploy_sc_testnet_local_vm(void) {
  volatile int vm_state = 0;
  vm_state = 1;
  if (vm_state != 1) return 1;
  vm_state = 2;
  return (vm_state == 2) ? 0 : 1;
}

int main(void) {
  return deploy_sc_testnet_local_vm();
}
