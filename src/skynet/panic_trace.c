void skynet_print_stack_trace(void) {
    /* basic freestanding trace */
    volatile unsigned long *fp;
    __asm__ volatile("mov %%rbp, %0" : "=r"(fp));
    for (int i = 0; i < 8 && fp; i++) {
        unsigned long ret = fp[1];
        fp = (unsigned long *)*fp;
        (void)ret;
    }
}
