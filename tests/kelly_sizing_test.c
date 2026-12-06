/* Paper position sizing tests: Kelly criterion variants (job #2545). */
#include <math.h>
#include <stdio.h>
#include "../src/paper/krakenbot/kelly_sizing.h"

static int fails;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)
#define NEAR(a, b) (fabs((a) - (b)) < 1e-9)

int main(void) {
    /* Full Kelly: p=0.6, 1:1 payoff -> 0.2; p=0.5, 2:1 -> 0.25. */
    CHECK(NEAR(kelly_full(0.6, 1.0, 1.0), 0.2), "0.6/1:1 = %f", kelly_full(0.6, 1.0, 1.0));
    CHECK(NEAR(kelly_full(0.5, 0.02, 0.01), 0.25), "0.5/2:1");
    /* No edge / negative edge -> 0, never negative (paper bot never shorts via Kelly). */
    CHECK(kelly_full(0.5, 1.0, 1.0) == 0.0, "breakeven");
    CHECK(kelly_full(0.3, 1.0, 1.0) == 0.0, "negative edge");
    /* Invalid inputs. */
    CHECK(kelly_full(0.0, 1, 1) == 0.0 && kelly_full(1.0, 1, 1) == 0.0, "p bounds");
    CHECK(kelly_full(0.6, 0.0, 1) == 0.0 && kelly_full(0.6, 1, -1) == 0.0, "payoff bounds");
    CHECK(kelly_full(NAN, 1, 1) == 0.0 && kelly_full(0.6, INFINITY, 1) == 0.0, "non-finite");

    /* Fractional and capped. */
    CHECK(NEAR(kelly_fractional(0.6, 1, 1, 0.5, 1.0), 0.1), "half kelly");
    CHECK(NEAR(kelly_fractional(0.6, 1, 1, 0.25, 1.0), 0.05), "quarter kelly");
    CHECK(NEAR(kelly_fractional(0.9, 1, 1, 1.0, 0.25), 0.25), "cap binds (full 0.8)");
    CHECK(kelly_fractional(0.6, 1, 1, 0.0, 1.0) == 0.0, "zero fraction");
    CHECK(kelly_fractional(0.6, 1, 1, 0.5, 0.0) == 0.0, "zero cap");
    /* Monotone: more edge never sizes smaller. */
    double prev = -1.0;
    for (int i = 50; i <= 95; i += 5) {
        double f = kelly_fractional(i / 100.0, 1, 1, 0.5, 1.0);
        CHECK(f >= prev, "monotone at p=%d", i);
        prev = f;
    }

    /* Fees shrink sizing; fees that kill the edge give 0.
     * p=0.55, win 1%, loss 1%: gross 0.10; with 0.52% round trip:
     * b = 0.0048/0.0152, f = 0.55 - 0.45/b < 0 -> 0. */
    double gross = kelly_after_fees(0.55, 0.01, 0.01, 0.0, 1.0, 1.0);
    double net_small = kelly_after_fees(0.55, 0.01, 0.01, 0.0005, 1.0, 1.0);
    CHECK(NEAR(gross, 0.1), "gross %f", gross);
    CHECK(net_small < gross && net_small > 0.0, "small fee shrinks %f", net_small);
    CHECK(kelly_after_fees(0.55, 0.01, 0.01, 0.0052, 1.0, 1.0) == 0.0, "Kraken taker round trip kills thin edge");
    CHECK(kelly_after_fees(0.55, 0.01, 0.01, -0.001, 1.0, 1.0) == 0.0, "negative fee rejected");

    /* From trade history with shrinkage. 6 wins of +2%, 4 losses of -1%:
     * p = 7/12, b = 2 -> f = 7/12 - (5/12)/2 = 9/24 = 0.375; half -> 0.1875. */
    double tr[10] = {0.02, -0.01, 0.02, 0.02, -0.01, 0.02, -0.01, 0.02, 0.02, -0.01};
    CHECK(NEAR(kelly_from_trades(tr, 10, 10, 0.5, 1.0), 0.1875), "history half kelly %f", kelly_from_trades(tr, 10, 10, 0.5, 1.0));
    CHECK(kelly_from_trades(tr, 10, 30, 0.5, 1.0) == 0.0, "below min_trades");
    double allwin[5] = {0.01, 0.02, 0.01, 0.03, 0.01};
    CHECK(kelly_from_trades(allwin, 5, 1, 1.0, 1.0) == 0.0, "no losses -> refuse to size");
    double bad[3] = {0.01, NAN, -0.01};
    CHECK(kelly_from_trades(bad, 3, 1, 1.0, 1.0) == 0.0, "NaN in history");
    /* Shrinkage is more conservative than raw frequency. */
    double raw = kelly_fractional(0.6, 0.02, 0.01, 0.5, 1.0);
    CHECK(kelly_from_trades(tr, 10, 10, 0.5, 1.0) < raw, "shrunk < raw");

    /* Continuous Kelly: mu 0.1%, sigma 2% per trade -> 2.5 full, capped. */
    CHECK(NEAR(kelly_continuous(0.001, 0.02, 1.0, 10.0), 2.5), "continuous full");
    CHECK(NEAR(kelly_continuous(0.001, 0.02, 0.1, 1.0), 0.25), "continuous tenth");
    CHECK(kelly_continuous(-0.001, 0.02, 1.0, 1.0) == 0.0, "negative drift");
    CHECK(kelly_continuous(0.001, 0.0, 1.0, 1.0) == 0.0, "zero sigma");

    /* Notional respects the hard per-coin cap. */
    CHECK(NEAR(kelly_position_notional(100000, 0.1875, 0.10), 10000), "per-coin cap binds");
    CHECK(NEAR(kelly_position_notional(100000, 0.05, 0.10), 5000), "kelly below cap");
    CHECK(kelly_position_notional(-5, 0.1, 0.1) == 0.0 && kelly_position_notional(1000, 0.1, 0) == 0.0, "guards");

    if (fails) { printf("kelly sizing: %d failure(s)\n", fails); return 1; }
    printf("kelly sizing: ok\n");
    return 0;
}
