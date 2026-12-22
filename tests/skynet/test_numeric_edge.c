#include <stdint.h>
#include <limits.h>
#include "test_framework.h"

static void test_u64_overflow(void)
{
    uint64_t a = UINT64_MAX;
    uint64_t b = 1;
    uint64_t result = a + b;
    ASSERT_EQ(result, 0);
}

static void test_u64_underflow(void)
{
    uint64_t a = 0;
    uint64_t b = 1;
    uint64_t result = a - b;
    ASSERT_EQ(result, UINT64_MAX);
}

static void test_i64_overflow(void)
{
    int64_t a = INT64_MAX;
    int64_t b = 1;
    int64_t result = a + b;
    ASSERT_EQ(result, INT64_MIN);
}

static void test_i64_underflow(void)
{
    int64_t a = INT64_MIN;
    int64_t b = 1;
    int64_t result = a - b;
    ASSERT_EQ(result, INT64_MAX);
}

static void test_u128_mul_overflow(void)
{
    __uint128_t a = ((__uint128_t)UINT64_MAX) * UINT64_MAX;
    __uint128_t expected = (__uint128_t)UINT64_MAX * UINT64_MAX;
    ASSERT_EQ(a, expected);
}

static void test_div_by_zero_guard(void)
{
    uint64_t a = 100;
    uint64_t b = 0;
    uint64_t result = 0;
    if (b != 0) {
        result = a / b;
    }
    ASSERT_EQ(result, 0);
}

static void test_shift_overflow(void)
{
    uint64_t a = 1;
    uint64_t result = a << 63;
    ASSERT_EQ(result, 0x8000000000000000ULL);

    result = a << 64;
    ASSERT_EQ(result, 0);
}

static void test_saturating_add(void)
{
    uint64_t a = UINT64_MAX - 10;
    uint64_t b = 20;
    uint64_t result = (a > UINT64_MAX - b) ? UINT64_MAX : a + b;
    ASSERT_EQ(result, UINT64_MAX);
}

static void test_saturating_sub(void)
{
    uint64_t a = 10;
    uint64_t b = 20;
    uint64_t result = (a < b) ? 0 : a - b;
    ASSERT_EQ(result, 0);
}

static void test_mul_overflow_check(void)
{
    uint64_t a = UINT64_MAX / 2 + 1;
    uint64_t b = 2;
    __uint128_t prod = (__uint128_t)a * b;
    ASSERT_EQ(prod > UINT64_MAX, 1);
}

TEST_SUITE(skynet_numeric_edge)
    TEST_CASE(test_u64_overflow)
    TEST_CASE(test_u64_underflow)
    TEST_CASE(test_i64_overflow)
    TEST_CASE(test_i64_underflow)
    TEST_CASE(test_u128_mul_overflow)
    TEST_CASE(test_div_by_zero_guard)
    TEST_CASE(test_shift_overflow)
    TEST_CASE(test_saturating_add)
    TEST_CASE(test_saturating_sub)
    TEST_CASE(test_mul_overflow_check)
TEST_SUITE_END()
