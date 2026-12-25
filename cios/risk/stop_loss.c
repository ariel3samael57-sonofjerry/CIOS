#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double entry_price;
    double atr;
    double fixed_pct;
    double trailing_mult;
    double highest_since_entry;
    double lowest_since_entry;
    bool is_long;
    bool is_active;
} StopLossState;

typedef struct {
    double stop_price;
    bool triggered;
} StopLossResult;

static double max_double(double a, double b) {
    return a > b ? a : b;
}

static double min_double(double a, double b) {
    return a < b ? a : b;
}

void stop_loss_init(StopLossState *s, double entry, double atr, double fixed_pct, double trailing_mult, bool is_long) {
    s->entry_price = entry;
    s->atr = atr;
    s->fixed_pct = fixed_pct;
    s->trailing_mult = trailing_mult;
    s->highest_since_entry = entry;
    s->lowest_since_entry = entry;
    s->is_long = is_long;
    s->is_active = true;
}

StopLossResult stop_loss_update(StopLossState *s, double current_price) {
    StopLossResult res = {0.0, false};
    if (!s->is_active) {
        return res;
    }

    if (s->is_long) {
        if (current_price > s->highest_since_entry) {
            s->highest_since_entry = current_price;
        }
        double fixed_stop = s->entry_price * (1.0 - s->fixed_pct);
        double trailing_stop = s->highest_since_entry - (s->atr * s->trailing_mult);
        s->stop_price = max_double(fixed_stop, trailing_stop);
        if (current_price <= s->stop_price) {
            res.triggered = true;
            s->is_active = false;
        }
    } else {
        if (current_price < s->lowest_since_entry) {
            s->lowest_since_entry = current_price;
        }
        double fixed_stop = s->entry_price * (1.0 + s->fixed_pct);
        double trailing_stop = s->lowest_since_entry + (s->atr * s->trailing_mult);
        s->stop_price = min_double(fixed_stop, trailing_stop);
        if (current_price >= s->stop_price) {
            res.triggered = true;
            s->is_active = false;
        }
    }
    res.stop_price = s->stop_price;
    return res;
}

#ifdef CIOS_TEST
#include <stdio.h>
#include <math.h>

static int tests_passed = 0;
static int tests_failed = 0;

#define ASSERT_EQ(a, b) do { \
    if ((a) != (b)) { \
        printf("FAIL: %s:%d: %s != %s\n", __FILE__, __LINE__, #a, #b); \
        tests_failed++; \
        return; \
    } else { \
        tests_passed++; \
    } \
} while(0)

#define ASSERT_NEAR(a, b, eps) do { \
    if (fabs((a) - (b)) > (eps)) { \
        printf("FAIL: %s:%d: %f != %f\n", __FILE__, __LINE__, (a), (b)); \
        tests_failed++; \
        return; \
    } else { \
        tests_passed++; \
    } \
} while(0)

void test_long_fixed_stop(void) {
    StopLossState s;
    stop_loss_init(&s, 100.0, 2.0, 0.05, 3.0, true);
    StopLossResult r = stop_loss_update(&s, 94.0);
    ASSERT_EQ(r.triggered, true);
    ASSERT_EQ(s.is_active, false);
}

void test_long_trailing_stop(void) {
    StopLossState s;
    stop_loss_init(&s, 100.0, 2.0, 0.05, 3.0, true);
    stop_loss_update(&s, 110.0);
    StopLossResult r = stop_loss_update(&s, 104.0);
    ASSERT_EQ(r.triggered, true);
    ASSERT_NEAR(s.stop_price, 104.0, 0.001);
}

void test_short_fixed_stop(void) {
    StopLossState s;
    stop_loss_init(&s, 100.0, 2.0, 0.05, 3.0, false);
    StopLossResult r = stop_loss_update(&s, 106.0);
    ASSERT_EQ(r.triggered, true);
    ASSERT_EQ(s.is_active, false);
}

void test_short_trailing_stop(void) {
    StopLossState s;
    stop_loss_init(&s, 100.0, 2.0, 0.05, 3.0, false);
    stop_loss_update(&s, 90.0);
    StopLossResult r = stop_loss_update(&s, 96.0);
    ASSERT_EQ(r.triggered, true);
    ASSERT_NEAR(s.stop_price, 96.0, 0.001);
}

void test_no_trigger(void) {
    StopLossState s;
    stop_loss_init(&s, 100.0, 2.0, 0.05, 3.0, true);
    StopLossResult r = stop_loss_update(&s, 98.0);
    ASSERT_EQ(r.triggered, false);
    ASSERT_EQ(s.is_active, true);
}

int main(void) {
    test_long_fixed_stop();
    test_long_trailing_stop();
    test_short_fixed_stop();
    test_short_trailing_stop();
    test_no_trigger();
    printf("Passed: %d, Failed: %d\n", tests_passed, tests_failed);
    return tests_failed > 0 ? 1 : 0;
}
#endif
