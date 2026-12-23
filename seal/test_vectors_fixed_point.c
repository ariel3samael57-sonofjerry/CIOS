#include <stdint.h>
#include <stdio.h>

typedef struct {
    int64_t value;
    int scale;
} seal_fp_t;

seal_fp_t seal_fp_from_int(int64_t v, int scale) {
    seal_fp_t r;
    r.value = v;
    r.scale = scale;
    return r;
}

int64_t seal_fp_to_int(seal_fp_t fp) {
    if (fp.scale == 0) return fp.value;
    if (fp.value >= 0) return (fp.value + (1LL << (fp.scale - 1))) >> fp.scale;
    else return -(((-fp.value) + (1LL << (fp.scale - 1))) >> fp.scale);
}

int main(void) {
    int failures = 0;
    
    // Test 1: Zero
    seal_fp_t z = seal_fp_from_int(0, 8);
    if (seal_fp_to_int(z) != 0) { printf("FAIL: zero\n"); failures++; }

    // Test 2: Positive integer
    seal_fp_t p = seal_fp_from_int(10000, 8); // 10000 / 256 = 39.0625 -> 39
    if (seal_fp_to_int(p) != 39) { printf("FAIL: positive\n"); failures++; }

    // Test 3: Negative integer
    seal_fp_t n = seal_fp_from_int(-10000, 8); // -10000 / 256 = -39.0625 -> -39
    if (seal_fp_to_int(n) != -39) { printf("FAIL: negative\n"); failures++; }

    // Test 4: Rounding up
    seal_fp_t r = seal_fp_from_int(129, 8); // 129 / 256 = 0.5039 -> 1
    if (seal_fp_to_int(r) != 1) { printf("FAIL: round up\n"); failures++; }

    if (failures == 0) printf("PASS\n");
    return failures;
}
