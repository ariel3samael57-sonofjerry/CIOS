int test_numeric_edges(void) {
    int8_t i = -128; uint64_t u = 0; float f = 1.0f/0.0f;
    if (i + 1 != -127 || u - 1 != UINT64_MAX || f != INFINITY) return 0;
    return 1;
}
