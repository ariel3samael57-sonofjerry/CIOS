#include <stdint.h>
#include <math.h>

typedef struct {
    double price;
    double vol;
    double stop;
} StopState;

static double clamp(double v, double lo, double hi) {
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

void stoploss_update(StopState *s, double price, double vol) {
    if (!s) return;
    s->price = price;
    s->vol = vol;
    double dist = 2.0 * vol;
    dist = clamp(dist, 0.001, 0.05);
    s->stop = price - dist;
}

int stoploss_triggered(const StopState *s, double price) {
    if (!s) return 0;
    return price <= s->stop;
}

/* Tests */
#include <assert.h>

void test_stoploss_basic(void) {
    StopState s = {0};
    stoploss_update(&s, 100.0, 0.01);
    assert(s.stop == 99.98);
    assert(!stoploss_triggered(&s, 99.99));
    assert(stoploss_triggered(&s, 99.98));
}

void test_stoploss_clamp_low(void) {
    StopState s = {0};
    stoploss_update(&s, 100.0, 0.0001);
    assert(s.stop == 99.999);
}

void test_stoploss_clamp_high(void) {
    StopState s = {0};
    stoploss_update(&s, 100.0, 0.1);
    assert(s.stop == 95.0);
}

void test_stoploss_null(void) {
    stoploss_update(NULL, 100.0, 0.01);
    assert(!stoploss_triggered(NULL, 100.0));
}

int main(void) {
    test_stoploss_basic();
    test_stoploss_clamp_low();
    test_stoploss_clamp_high();
    test_stoploss_null();
    return 0;
}
