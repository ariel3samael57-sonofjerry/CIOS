/* test vectors for fixed-point arithmetic */
static const struct { int64_t a; int64_t b; int64_t sum; } fp_vec[] = {
    {0x00010000, 0x00020000, 0x00030000},
    {0xFFFF0000, 0x00010000, 0x00000000},
    {0x80000000, 0x80000000, 0x00000000},
};
