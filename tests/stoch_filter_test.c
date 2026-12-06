/* Host test for src/paper/krakenbot/stoch_filter.c */
#include <math.h>
#include <stdio.h>
#include "../src/paper/krakenbot/stoch_filter.h"

static int fails;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

#define N 40
int main(void) {
    /* Fast stochastic (no smoothing) on a hand-checkable series. */
    stoch_config f = {3, 1, 1, 20, 80, 2};
    double h3[4] = {10, 12, 11, 13}, l3[4] = {8, 9, 9, 10}, c3[4] = {9, 11, 10, 12.5};
    double k3[4], d3[4];
    CHECK(stoch_compute(h3, l3, c3, 4, &f, k3, d3) == 2, "first valid");
    /* bar 2: hi 12 lo 8 -> (10-8)/4 = 50; bar 3: hi 13 lo 9 -> 3.5/4 = 87.5 */
    CHECK(fabs(k3[2] - 50.0) < 1e-9 && fabs(k3[3] - 87.5) < 1e-9, "k %f %f", k3[2], k3[3]);
    CHECK(d3[3] == k3[3], "d_period 1 means d == k");

    /* Decline into oversold then a sharp turn up: one bullish cross. */
    double h[N], l[N], c[N];
    for (int i = 0; i < N; i++) {
        double px = (i < 25) ? 100.0 - i : 75.0 + 2.0 * (i - 25);
        c[i] = px; h[i] = px + 0.5; l[i] = px - 0.5;
    }
    stoch_config cfg;
    stoch_default_config(&cfg);
    double k[N], d[N];
    long first = stoch_compute(h, l, c, N, &cfg, k, d);
    CHECK(first == 13 + 2 + 2, "first=%ld", first);
    for (int i = 0; i < N; i++) CHECK(k[i] >= 0.0 && k[i] <= 100.0, "k range %d", i);
    int bull = -1, nb = 0;
    for (size_t i = 0; i < N; i++) {
        int x = stoch_cross_at(k, d, N, i, (size_t)first, &cfg);
        if (x == 1) { bull = (int)i; nb++; }
        CHECK(x != 2, "no bearish cross expected at %zu", i);
    }
    CHECK(nb == 1 && bull >= 25 && bull <= 28, "bull cross at %d (n=%d)", bull, nb);

    /* Pruning: entries near the cross survive, others are dropped. */
    size_t e[5] = {10, 20, (size_t)bull, (size_t)bull + 2, (size_t)bull + 5};
    long kept = stoch_prune_entries(h, l, c, N, &cfg, STOCH_SIDE_LONG, e, 5);
    CHECK(kept == 2 && e[0] == (size_t)bull && e[1] == (size_t)bull + 2, "kept=%ld e0=%zu e1=%zu", kept, e[0], e[1]);
    size_t e2[2] = {(size_t)bull, (size_t)bull + 1};
    CHECK(stoch_prune_entries(h, l, c, N, &cfg, STOCH_SIDE_SHORT, e2, 2) == 0, "short side prunes all");

    /* Flat market: raw %K neutral 50, no crosses, no NaN. */
    double fl[N];
    for (int i = 0; i < N; i++) fl[i] = 5.0;
    long ff = stoch_compute(fl, fl, fl, N, &cfg, k, d);
    for (int i = 0; i < N; i++) CHECK(k[i] == 50.0 && d[i] == 50.0, "flat %d", i);
    for (size_t i = 0; i < N; i++) CHECK(stoch_cross_at(k, d, N, i, (size_t)ff, &cfg) == 0, "flat cross %zu", i);

    /* Guards. */
    stoch_config bad = cfg; bad.oversold = 90;
    CHECK(stoch_compute(h, l, c, N, &bad, k, d) == -1, "oversold >= overbought");
    CHECK(stoch_compute(h, l, c, 5, &cfg, k, d) == -1, "too short");
    CHECK(stoch_prune_entries(h, l, c, N, &cfg, STOCH_SIDE_LONG, NULL, 3) == -1, "null entries");

    if (fails) { printf("stoch filter: %d failure(s)\n", fails); return 1; }
    printf("stoch filter: ok\n");
    return 0;
}
