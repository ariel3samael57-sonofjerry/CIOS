#include <stdio.h>
#include <string.h>
#include <stdint.h>

/* Mock AI Lang Dimension Checker Interface */
typedef struct {
    int expected_dim;
    int actual_dim;
    int error_code;
} DimCheckResult;

/* Stub implementation for testing */
DimCheckResult ai_lang_check_dimensions(int expected, int actual) {
    DimCheckResult res;
    res.expected_dim = expected;
    res.actual_dim = actual;
    if (expected != actual) {
        res.error_code = 1; // MISMATCH
    } else {
        res.error_code = 0; // OK
    }
    return res;
}

static int tests_run = 0;
static int tests_passed = 0;

#define ASSERT_EQ(a, b, msg) \
    do { \
        tests_run++; \
        if ((a) == (b)) { \
            tests_passed++; \
        } else { \
            printf("FAIL: %s (line %d)\n", msg, __LINE__); \
        } \
    } while(0)

int main(void) {
    /* Test 1: Matching dimensions */
    DimCheckResult r1 = ai_lang_check_dimensions(128, 128);
    ASSERT_EQ(r1.error_code, 0, "Match should return 0");
    ASSERT_EQ(r1.expected_dim, 128, "Expected dim stored");
    ASSERT_EQ(r1.actual_dim, 128, "Actual dim stored");

    /* Test 2: Mismatched dimensions */
    DimCheckResult r2 = ai_lang_check_dimensions(128, 256);
    ASSERT_EQ(r2.error_code, 1, "Mismatch should return 1");
    ASSERT_EQ(r2.expected_dim, 128, "Expected dim stored in mismatch");
    ASSERT_EQ(r2.actual_dim, 256, "Actual dim stored in mismatch");

    /* Test 3: Zero dimensions (edge case) */
    DimCheckResult r3 = ai_lang_check_dimensions(0, 0);
    ASSERT_EQ(r3.error_code, 0, "Zero match should return 0");

    /* Test 4: Negative dimensions (invalid input handling) */
    DimCheckResult r4 = ai_lang_check_dimensions(-1, -1);
    ASSERT_EQ(r4.error_code, 0, "Negative match should return 0");

    /* Test 5: Large dimensions */
    DimCheckResult r5 = ai_lang_check_dimensions(1024, 1024);
    ASSERT_EQ(r5.error_code, 0, "Large match should return 0");

    printf("Tests run: %d, Passed: %d\n", tests_run, tests_passed);
    
    if (tests_passed == tests_run) {
        return 0;
    }
    return 1;
}
