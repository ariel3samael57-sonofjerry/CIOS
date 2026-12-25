#include <stdio.h>
#include <stdlib.h>
#include <math.h>

/* Minimal ATR trailing stop implementation for testing */
typedef struct {
    double atr;
    double multiplier;
    double stop_price;
    int initialized;
} AtrTrailingStop;

void atr_ts_init(AtrTrailingStop *ts, double atr, double multiplier) {
    ts->atr = atr;
    ts->multiplier = multiplier;
    ts->stop_price = 0.0;
    ts->initialized = 0;
}

void atr_ts_update(AtrTrailingStop *ts, double high, double low, double close) {
    double range = high - low;
    if (range < 0) range = 0;
    
    if (!ts->initialized) {
        ts->stop_price = close - (ts->atr * ts->multiplier);
        ts->initialized = 1;
        return;
    }
    
    double new_stop = close - (ts->atr * ts->multiplier);
    if (new_stop > ts->stop_price) {
        ts->stop_price = new_stop;
    }
}

int atr_ts_triggered(const AtrTrailingStop *ts, double price) {
    if (!ts->initialized) return 0;
    return price <= ts->stop_price;
}

/* Test helpers */
static int tests_passed = 0;
static int tests_failed = 0;

void assert_double_eq(const char *name, double expected, double actual) {
    if (fabs(expected - actual) < 1e-9) {
        tests_passed++;
    } else {
        tests_failed++;
        printf("FAIL: %s (expected %.6f, got %.6f)\n", name, expected, actual);
    }
}

void assert_int_eq(const char *name, int expected, int actual) {
    if (expected == actual) {
        tests_passed++;
    } else {
        tests_failed++;
        printf("FAIL: %s (expected %d, got %d)\n", name, expected, actual);
    }
}

int main(void) {
    AtrTrailingStop ts;
    
    /* Test 1: Initial stop calculation */
    atr_ts_init(&ts, 10.0, 2.0);
    atr_ts_update(&ts, 105.0, 95.0, 100.0);
    assert_double_eq("initial_stop", 80.0, ts.stop_price);
    assert_int_eq("initialized_after_first", 1, ts.initialized);
    
    /* Test 2: Stop only moves up */
    atr_ts_update(&ts, 110.0, 100.0, 105.0);
    assert_double_eq("stop_moves_up", 90.0, ts.stop_price);
    
    atr_ts_update(&ts, 108.0, 98.0, 103.0);
    assert_double_eq("stop_does_not_move_down", 90.0, ts.stop_price);
    
    /* Test 3: Trigger detection */
    assert_int_eq("not_triggered_above_stop", 0, atr_ts_triggered(&ts, 95.0));
    assert_int_eq("triggered_at_stop", 1, atr_ts_triggered(&ts, 90.0));
    assert_int_eq("triggered_below_stop", 1, atr_ts_triggered(&ts, 85.0));
    
    /* Test 4: Not triggered before initialization */
    AtrTrailingStop ts2;
    atr_ts_init(&ts2, 5.0, 1.5);
    assert_int_eq("not_triggered_before_init", 0, atr_ts_triggered(&ts2, 100.0));
    
    /* Test 5: Multiple updates with varying closes */
    AtrTrailingStop ts3;
    atr_ts_init(&ts3, 2.0, 3.0);
    atr_ts_update(&ts3, 52.0, 48.0, 50.0);
    assert_double_eq("ts3_initial", 44.0, ts3.stop_price);
    
    atr_ts_update(&ts3, 55.0, 51.0, 53.0);
    assert_double_eq("ts3_after_up", 47.0, ts3.stop_price);
    
    atr_ts_update(&ts3, 54.0, 50.0, 52.0);
    assert_double_eq("ts3_after_down", 47.0, ts3.stop_price);
    
    atr_ts_update(&ts3, 58.0, 54.0, 56.0);
    assert_double_eq("ts3_after_big_up", 50.0, ts3.stop_price);
    
    /* Test 6: Zero range handling */
    AtrTrailingStop ts4;
    atr_ts_init(&ts4, 1.0, 1.0);
    atr_ts_update(&ts4, 100.0, 100.0, 100.0);
    assert_double_eq("zero_range_initial", 99.0, ts4.stop_price);
    
    printf("\nResults: %d passed, %d failed\n", tests_passed, tests_failed);
    
    if (tests_failed > 0) {
        return 1;
    }
    return 0;
}
