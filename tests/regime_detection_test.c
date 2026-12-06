/* Host test for the dual-EMA-slope + ADX regime filter (paper evolve). */
#include <math.h>
#include <stdio.h>
#include "../src/regime_detection.h"

static int fails = 0;
#define CHECK(c, msg) do { if (!(c)) { printf("FAIL %s\n", msg); fails++; } } while (0)
#define N 300

static double H[N], L[N], C[N], A[N];
static regime_t R[N];

static void bars(double (*f)(int)) {
    for (int i = 0; i < N; i++) { C[i] = f(i); H[i] = C[i] * 1.002; L[i] = C[i] * 0.998; }
}
static double f_up(int i) { return 100.0 * pow(1.004, i); }
static double f_down(int i) { return 100.0 * pow(0.996, i); }
static double f_range(int i) { return 100.0 + 2.0 * sin(i * 0.5); }

static int count(regime_t r, int from) { int k = 0; for (int i = from; i < N; i++) k += R[i] == r; return k; }

int main(void) {
    regime_config cfg;
    regime_default_config(&cfg);

    bars(f_up);
    CHECK(regime_adx(H, L, C, N, 14, A) == 0, "adx ok");
    CHECK(A[10] == 0.0 && A[27] > 0.0, "adx warm-up then defined");
    CHECK(A[N - 1] > 50.0, "steady uptrend has high ADX");
    CHECK(regime_classify(H, L, C, N, &cfg, R) == 0, "classify ok");
    CHECK(R[0] == REGIME_UNKNOWN && R[49] == REGIME_UNKNOWN, "warm-up unknown");
    CHECK(count(REGIME_TREND_UP, 100) == N - 100, "uptrend classified TREND_UP");

    bars(f_down);
    regime_classify(H, L, C, N, &cfg, R);
    CHECK(count(REGIME_TREND_DOWN, 100) == N - 100, "downtrend classified TREND_DOWN");

    bars(f_range);
    regime_adx(H, L, C, N, 14, A);
    CHECK(A[N - 1] < 25.0, "oscillation has low ADX");
    regime_classify(H, L, C, N, &cfg, R);
    CHECK(count(REGIME_RANGE, 100) == N - 100, "oscillation classified RANGE");

    /* Causality: classification of bar i must not change when later bars change. */
    bars(f_up);
    regime_classify(H, L, C, N, &cfg, R);
    regime_t at150 = R[150];
    for (int i = 151; i < N; i++) { C[i] = 50.0; H[i] = 51.0; L[i] = 49.0; }
    regime_classify(H, L, C, N, &cfg, R);
    CHECK(R[150] == at150, "no lookahead");

    /* Entry filter. */
    CHECK(regime_allows_entry(REGIME_TREND_UP, STRAT_TREND_FOLLOW, SIDE_LONG), "trend long in uptrend");
    CHECK(!regime_allows_entry(REGIME_TREND_UP, STRAT_TREND_FOLLOW, SIDE_SHORT), "no trend short in uptrend");
    CHECK(regime_allows_entry(REGIME_TREND_DOWN, STRAT_TREND_FOLLOW, SIDE_SHORT), "trend short in downtrend");
    CHECK(!regime_allows_entry(REGIME_RANGE, STRAT_TREND_FOLLOW, SIDE_LONG), "no trend-follow in range");
    CHECK(regime_allows_entry(REGIME_RANGE, STRAT_MEAN_REVERT, SIDE_SHORT), "mean revert in range");
    CHECK(!regime_allows_entry(REGIME_TREND_UP, STRAT_MEAN_REVERT, SIDE_LONG), "no mean revert in trend");
    CHECK(!regime_allows_entry(REGIME_UNKNOWN, STRAT_MEAN_REVERT, SIDE_LONG), "nothing during warm-up");

    /* Per-regime stats. */
    regime_stats st;
    regime_stats_reset(&st);
    regime_stats_add(&st, REGIME_RANGE, 1.5);
    regime_stats_add(&st, REGIME_RANGE, -0.5);
    regime_stats_add(&st, REGIME_TREND_UP, 2.0);
    regime_stats_add(&st, (regime_t)9, 100.0); /* ignored */
    CHECK(st.trades[REGIME_RANGE] == 2 && st.wins[REGIME_RANGE] == 1 && fabs(st.net_pnl[REGIME_RANGE] - 1.0) < 1e-12, "range stats");
    CHECK(st.trades[REGIME_TREND_UP] == 1 && st.trades[REGIME_TREND_DOWN] == 0, "trend stats");

    /* Guards. */
    CHECK(regime_classify(NULL, L, C, N, &cfg, R) == -1, "NULL high");
    regime_config bad = cfg; bad.ema_fast = 60;
    CHECK(regime_classify(H, L, C, N, &bad, R) == -1, "fast >= slow");
    CHECK(regime_adx(H, L, C, 1, 14, A) == -1, "n < 2");

    if (fails) { printf("regime detection: %d failure(s)\n", fails); return 1; }
    printf("regime detection: ok\n");
    return 0;
}
