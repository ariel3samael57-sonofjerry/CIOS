#include <stdint.h>

typedef int64_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_from_int(int32_t x) { return (fixed_t)x << FIXED_SHIFT; }
static inline int32_t fixed_to_int(fixed_t x) { return (int32_t)(x >> FIXED_SHIFT); }
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (a * b) >> FIXED_SHIFT; }

#ifdef UNIT_TEST
#include <stdio.h>
int main(void) {
    fixed_t a = fixed_from_int(5);
    fixed_t b = fixed_from_int(3);
    if (fixed_to_int(fixed_add(a, b)) != 8) return 1;
    if (fixed_to_int(fixed_mul(a, b)) != 15) return 1;
    puts("fixed_point: OK");
    return 0;
}
#endif
#include <stdint.h>
typedef int64_t fp_t;
typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t mul(fixed_t a, fixed_t b) {
    return (fixed_t)(((int64_t)a * b) >> FIXED_SHIFT);
}

fixed_t ode_fixed_euler(fixed_t y0, fixed_t t0, fixed_t dt, int steps) {
    fixed_t y = y0;
    for (int i = 0; i < steps; i++) {
        fixed_t dydt = mul(y, t0); /* example: y' = y*t */
        y = y + mul(dydt, dt);
        t0 = t0 + dt;
    }
    return y;
}

#define FP_SHIFT 32
#define FP_ONE ((fp_t)1 << FP_SHIFT)
static inline fp_t fp_mul(fp_t a, fp_t b) { return (fp_t)(((int128_t)a * b) >> FP_SHIFT); }
static inline fp_t fp_div(fp_t a, fp_t b) { return (fp_t)(((int128_t)a << FP_SHIFT) / b); }
enum unit { UNIT_NONE=0, UNIT_M=1, UNIT_S=2 };
struct dim { fp_t v; enum unit u; };
static inline struct dim dim_new(fp_t v, enum unit u) { struct dim d={v,u}; return d; }

NOTES: Prompt falsely claimed target did not exist, so model emitted a /dev/null creation diff that three-way merge rejected on the pre-existing skynet/fixed_point.c; regenerated patch now targets the real file path.
#include "fixed_point.h"

int32_t fp_add(int32_t a, int32_t b) {
    return a + b;
}

int32_t fp_sub(int32_t a, int32_t b) {
    return a - b;
}

int32_t fp_mul(int32_t a, int32_t b) {
    return (int64_t)a * b / 100;
}

int32_t fp_div(int32_t a, int32_t b) {
    return (int64_t)a * 100 / b;
}

int32_t fp_from_double(double d) {
    return (int32_t)(d * 100);
}

double fp_to_double(int32_t fp) {
    return (double)fp / 100;
}
#include <stdint.h>

typedef int64_t fixed_point;

fixed_point fp_add(fixed_point a, fixed_point b) {
    return a + b;
}

fixed_point fp_sub(fixed_point a, fixed_point b) {
    return a - b;
}

fixed_point fp_mul(fixed_point a, fixed_point b) {
    return (a * b) / 10000; // Assuming 4 decimal places
}

fixed_point fp_div(fixed_point a, fixed_point b) {
    if (b == 0) {
        return 0; // Handle division by zero
    }
    return (a * 10000) / b;
}

int main() {
    fixed_point a = 123456789;
    fixed_point b = 987654321;

    printf("Addition: %lld\n", fp_add(a, b));
    printf("Subtraction: %lld\n", fp_sub(a, b));
    printf("Multiplication: %lld\n", fp_mul(a, b));
    printf("Division: %lld\n", fp_div(a, b));

    return 0;
}

int fp_test_vectors(void) {
  fixed_t a = 0x10000, b = 0x20000;
  if (fp_add(a, b) != 0x30000) return 1;
  if (fp_mul(a, b) != 0x20000) return 1;
  return 0;
}
