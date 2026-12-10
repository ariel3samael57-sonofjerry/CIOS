// test_vectors/fixed_point.c
// fixed-point add/mul vectors for contract verification
static int fp_add(int a, int b) { return a + b; }
static int fp_mul(int a, int b, int shift) { return (a * b) >> shift; }

int main(void) {
    if (fp_add(0x1000, 0x0200) != 0x1200) return 1;
    if (fp_mul(0x0800, 0x0800, 12) != 0x0400) return 1;
    return 0;
}
