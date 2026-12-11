void cios_test_coverage_stub(void) {
    /* minimal coverage hook for host CI */
    volatile int c = 0;
    c++;
    (void)c;
}
