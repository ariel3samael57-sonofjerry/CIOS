int skynet_syscall_stub(int op, void *arg) {
    if (op == 1) return 0; /* simulation step */
    return -1;
}
