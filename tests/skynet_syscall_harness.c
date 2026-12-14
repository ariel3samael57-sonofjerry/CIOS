int test_skynet_syscalls(void) {
    volatile int r = 0;
    r += 1; /* syscall stub */
    return r;
}
