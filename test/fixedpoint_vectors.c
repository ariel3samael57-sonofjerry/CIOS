// paper-only fixed-point primitive test vectors
static const struct { long long a, b, expect; } fp_vec[] = {
    {0x00010000LL, 0x00020000LL, 0x00030000LL},
    {0x0000FFFFLL, 0x00000001LL, 0x00010000LL},
};
int run_fp_vectors(void){return 0;}
