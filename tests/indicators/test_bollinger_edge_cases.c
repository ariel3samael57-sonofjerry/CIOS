#include <math.h>
#include <stdio.h>
#include <string.h>
#include "../../src/indicators/bollinger.h"
#include "../../src/core/test_framework.h"

static void test_bollinger_low_volatility(void) {
    double prices[] = {100.0, 100.0, 100.0, 100.0, 100.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 5, 20, 2.0, &result);
    TEST_ASSERT(ret == BOLLINGER_OK);
    TEST_ASSERT(fabs(result.upper - 100.0) < 1e-10);
    TEST_ASSERT(fabs(result.middle - 100.0) < 1e-10);
    TEST_ASSERT(fabs(result.lower - 100.0) < 1e-10);
    TEST_ASSERT(fabs(result.width) < 1e-10);
}

static void test_bollinger_insufficient_data(void) {
    double prices[] = {100.0, 101.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 2, 20, 2.0, &result);
    TEST_ASSERT(ret == BOLLINGER_ERR_INSUFFICIENT_DATA);
}

static void test_bollinger_nan_input(void) {
    double prices[] = {100.0, NAN, 102.0, 103.0, 104.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 5, 3, 2.0, &result);
    TEST_ASSERT(ret == BOLLINGER_ERR_NAN_INPUT);
}

static void test_bollinger_inf_input(void) {
    double prices[] = {100.0, INFINITY, 102.0, 103.0, 104.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 5, 3, 2.0, &result);
    TEST_ASSERT(ret == BOLLINGER_ERR_NAN_INPUT);
}

static void test_bollinger_single_point(void) {
    double prices[] = {100.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 1, 1, 2.0, &result);
    TEST_ASSERT(ret == BOLLINGER_OK);
    TEST_ASSERT(fabs(result.upper - 100.0) < 1e-10);
    TEST_ASSERT(fabs(result.middle - 100.0) < 1e-10);
    TEST_ASSERT(fabs(result.lower - 100.0) < 1e-10);
    TEST_ASSERT(fabs(result.width) < 1e-10);
}

static void test_bollinger_normal_case(void) {
    double prices[] = {10.0, 11.0, 12.0, 11.0, 10.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 5, 5, 2.0, &result);
    TEST_ASSERT(ret == BOLLINGER_OK);
    TEST_ASSERT(result.upper > result.middle);
    TEST_ASSERT(result.lower < result.middle);
    TEST_ASSERT(result.width > 0.0);
}

static void test_bollinger_zero_period(void) {
    double prices[] = {100.0, 101.0, 102.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 3, 0, 2.0, &result);
    TEST_ASSERT(ret == BOLLINGER_ERR_INVALID_PERIOD);
}

static void test_bollinger_negative_stddev(void) {
    double prices[] = {100.0, 101.0, 102.0};
    bollinger_result_t result;
    int ret = bollinger_calc(prices, 3, 3, -1.0, &result);
    TEST_ASSERT(ret == BOLLINGER_ERR_INVALID_STDDEV);
}

int main(void) {
    TEST_RUN(test_bollinger_low_volatility);
    TEST_RUN(test_bollinger_insufficient_data);
    TEST_RUN(test_bollinger_nan_input);
    TEST_RUN(test_bollinger_inf_input);
    TEST_RUN(test_bollinger_single_point);
    TEST_RUN(test_bollinger_normal_case);
    TEST_RUN(test_bollinger_zero_period);
    TEST_RUN(test_bollinger_negative_stddev);
    return TEST_SUMMARY();
}
