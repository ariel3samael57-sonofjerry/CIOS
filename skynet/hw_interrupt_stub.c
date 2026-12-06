/* hardware interrupt stub example (paper only) */
void cios_hw_int_stub(void) {
    /* freestanding C11 stub: no libc, no secrets */
    volatile int handled = 0;
    handled = 1;
}
