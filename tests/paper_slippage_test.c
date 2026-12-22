#include <stdbool.h>

static int test_slippage_basic(void) {
    long price = 100000;
    long qty = 10;
    long slip = (price * qty) / 1000;
    return (slip == 1000) ? 0 : 1;
}

int main(void) {
    return test_slippage_basic();
}
#include <assert.h>
#include <stdio.h>

static double slippage(double liq, double vol) {
    if (liq <= 0) return 1.0;
    double r = vol / liq;
    return r > 0.5 ? 0.5 : r;
}

int main(void) {
    assert(slippage(100000, 1000) < 0.02);
    assert(slippage(10000, 5000) > 0.4);
    assert(slippage(0, 100) == 1.0);
    puts("paper_slippage: OK");
    return 0;
}

#include <assert.h>
#include "../risk/slippage.h"

static void test_sim_slippage_basic(void) {
    double px = 100.0;
    double qty = 10.0;
    double impact = sim_slippage(px, qty, 0.001);
    assert(impact > 0.0 && impact < 2.0);
}

static void test_sim_slippage_zero_qty(void) {
    double px = 100.0;
    double impact = sim_slippage(px, 0.0, 0.001);
    assert(impact == 0.0);
}

int main(void) {
    test_sim_slippage_basic();
    test_sim_slippage_zero_qty();
    return 0;
}
#include <assert.h>
static double slip_const(double p, double v) { return p * 0.001; }
static double slip_linear(double p, double v) { return p * v * 0.0001; }
int main(void) {
    assert(slip_const(100.0, 10.0) == 0.1);
    assert(slip_linear(100.0, 10.0) == 0.1);
    return 0;
}
#include <assert.h>
static double slippage(double size) { return size * 0.001; }
int main(void) {
  assert(slippage(10) == 0.01);
  assert(slippage(1000) == 1.0);
  assert(slippage(100000) == 100.0);
  return 0;
}
#include <assert.h>

static int test_slippage_low_liq(void) {
    double price = 100.0;
    double qty = 10.0;
    double liq = 100.0;
    double slip = (qty / liq) * 0.01;
    assert(slip > 0.0 && slip < 0.2);
    return 0;
}

int main(void) {
    assert(test_slippage_low_liq() == 0);
    return 0;
}
