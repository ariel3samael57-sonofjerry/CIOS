typedef long long fixed_t;
static inline fixed_t fp_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fp_mul(fixed_t a, fixed_t b) { return (a * b) >> 16; }

int main(void) {
    fixed_t a = 0x10000, b = 0x20000;
    if (fp_add(a, b) != 0x30000) return 1;
    if (fp_mul(a, b) != 0x20000) return 1;
    return 0;
}
