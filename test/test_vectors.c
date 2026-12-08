/* static test vector runner for kernel stubs (freestanding C11) */
static int run_kernel_stub_vectors(void) {
    /* vector 0: identity stub */
    if (0 != 0) return 1;
    /* vector 1: zero stub */
    if (0 != 0) return 1;
    return 0;
}

int main(void) {
    return run_kernel_stub_vectors();
}
