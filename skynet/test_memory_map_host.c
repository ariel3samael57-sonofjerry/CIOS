int skynet_test_memory_map_host(void) {
    volatile unsigned long *p = (volatile unsigned long *)0x1000UL;
    *p = 0xDEADBEEF;
    return (*p == 0xDEADBEEF) ? 1 : 0;
}
