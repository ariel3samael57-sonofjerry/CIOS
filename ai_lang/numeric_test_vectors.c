#include <stdint.h>
#include <stdio.h>

void generate_numeric_test_vectors(void) {
    int64_t a = 42, b = 7;
    printf("%lld %lld %lld\n", a + b, a * b, a - b);
    printf("%lld\n", (a > 0 && b > 0) ? a / b : 0);
}
