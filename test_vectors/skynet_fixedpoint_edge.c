/* test vectors for Skynet fixed-point edge cases */
static const struct { int64_t a, b, add, sub, mul; } skynet_fp_edges[] = {
    {0, 0, 0, 0, 0},
    {INT64_MAX, 1, INT64_MAX, INT64_MAX-1, INT64_MAX},
    {INT64_MIN, -1, INT64_MIN, INT64_MIN+1, INT64_MIN},
    {0x100000000LL, 0x100000000LL, 0x200000000LL, 0, 0x1000000000000000LL},
    {-1, 1, 0, -2, -1},
};
