void skynet_fp_edge(void) {
    volatile float z = 0.0f;
    volatile float i = 1.0f / z;
    volatile float n = 0.0f / z;
    (void)i; (void)n;
}
