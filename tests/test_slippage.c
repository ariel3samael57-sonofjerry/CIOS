#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "slippage.h"

static int tests_run = 0;
static int tests_passed = 0;

#define TEST(name) do { \
    printf("TEST %s: ", #name); \
    tests_run++; \
    if (name()) { \
        printf("PASS\n"); \
        tests_passed++; \
    } else { \
        printf("FAIL\n"); \
    } \
} while(0)

#define ASSERT_EQ(a, b) do { if ((a) != (b)) return 0; } while(0)
#define ASSERT_NEAR(a, b, eps) do { if (fabs((a) - (b)) > (eps)) return 0; } while(0)

static int test_slippage_zero_volume(void) {
    slippage_model_t *m = slippage_init(0.001, 0.1);
    ASSERT_EQ(m != NULL, 1);
    double s = slippage_calculate(m, 100.0, 0.0);
    ASSERT_EQ(s, 0.0);
    slippage_free(m);
    return 1;
}

static int test_slippage_linear_region(void) {
    slippage_model_t *m = slippage_init(0.001, 0.1);
    double s = slippage_calculate(m, 100.0, 50.0);
    ASSERT_NEAR(s, 5.0, 1e-9);
    slippage_free(m);
    return 1;
}

static int test_slippage_sqrt_region(void) {
    slippage_model_t *m = slippage_init(0.001, 0.1);
    double s = slippage_calculate(m, 100.0, 200.0);
    ASSERT_NEAR(s, 10.0 + 0.001 * sqrt(100.0) * 100.0, 1e-6);
    slippage_free(m);
    return 1;
}

static int test_slippage_buy_sell_symmetry(void) {
    slippage_model_t *m = slippage_init(0.001, 0.1);
    double s_buy = slippage_calculate(m, 100.0, 50.0);
    double s_sell = slippage_calculate(m, 100.0, -50.0);
    ASSERT_NEAR(s_buy, s_sell, 1e-9);
    slippage_free(m);
    return 1;
}

int main(void) {
    TEST(test_slippage_zero_volume);
    TEST(test_slippage_linear_region);
    TEST(test_slippage_sqrt_region);
    TEST(test_slippage_buy_sell_symmetry);
    printf("Results: %d/%d passed\n", tests_passed, tests_run);
    return tests_passed == tests_run ? 0 : 1;
}
