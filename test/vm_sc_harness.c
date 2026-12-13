void local_vm_test_sc_deploy(void) {
    int deployed = 0;
    if (vm_load_sc() == 0) deployed = 1;
    if (deployed) vm_run_sc();
}
