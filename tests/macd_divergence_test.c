/* Host test for the paper Kraken-bot MACD divergence detector. */
#include <math.h>
#include <stdio.h>
#include "../src/paper/krakenbot/macd_divergence.h"

static int fails = 0;
#define CHECK(c, msg) do { if (!(c)) { printf("FAIL %s\n", msg); fails++; } } while (0)

/* Down-leg to a low, bounce, then a slower, shallower-momentum drop to a lower low. */
static size_t build_bullish(double *p) {
    size_t n = 0;
    for (int i = 0; i < 40; i++) p[n++] = 100.0;
    for (int i = 1; i <= 20; i++) p[n++] = 100.0 - 1.0 * i;      /* sharp drop to 80 */
    for (int i = 1; i <= 15; i++) p[n++] = 80.0 + 0.6 * i;       /* bounce to 89 */
    for (int i = 1; i <= 30; i++) p[n++] = 89.0 - 0.32 * i;      /* slow drop to 79.4 */
    for (int i = 1; i <= 15; i++) p[n++] = 79.4 + 0.5 * i;       /* recovery */
    return n;
}

int main(void) {
    double p[400], m[400], s[400], h[400];
    macd_div_config cfg;
    macd_div_default_config(&cfg);
    macd_div_event ev[16];

    /* MACD basics: constant price -> zero MACD; rising -> positive. */
    double flat[60];
    for (int i = 0; i < 60; i++) flat[i] = 50.0;
    CHECK(macd_compute(flat, 60, 12, 26, 9, m, s, h) == 0 && fabs(m[59]) < 1e-12, "flat macd 0");
    double up[60];
    for (int i = 0; i < 60; i++) up[i] = 50.0 + i;
    CHECK(macd_compute(up, 60, 12, 26, 9, m, s, h) == 0 && m[59] > 0 && fabs(h[59] - (m[59] - s[59])) < 1e-12, "rising macd > 0");
    CHECK(macd_compute(up, 10, 12, 26, 9, m, NULL, NULL) == -1, "n < slow rejected");
    CHECK(macd_compute(up, 60, 26, 12, 9, m, NULL, NULL) == -1, "fast >= slow rejected");

    /* Bullish divergence. */
    size_t n = build_bullish(p);
    int k = macd_divergence_detect(p, n, &cfg, ev, 16);
    int bull = 0;
    for (int i = 0; i < k; i++) if (ev[i].kind == MACD_DIV_BULLISH) {
        bull++;
        CHECK(ev[i].price_now < ev[i].price_prev && ev[i].macd_now > ev[i].macd_prev, "bullish shape");
        CHECK(ev[i].confirm_at == ev[i].pivot + (size_t)cfg.pivot_span, "confirmed after span (no lookahead)");
    }
    CHECK(bull >= 1, "bullish divergence found");
    for (int i = 0; i < k; i++) CHECK(ev[i].kind != MACD_DIV_BEARISH, "no false bearish on bullish fixture");

    /* Bearish divergence: mirror the fixture around 100. */
    double q[400];
    for (size_t i = 0; i < n; i++) q[i] = 200.0 - p[i];
    k = macd_divergence_detect(q, n, &cfg, ev, 16);
    int bear = 0;
    for (int i = 0; i < k; i++) {
        if (ev[i].kind == MACD_DIV_BEARISH) {
            bear++;
            CHECK(ev[i].price_now > ev[i].price_prev && ev[i].macd_now < ev[i].macd_prev, "bearish shape");
        }
        CHECK(ev[i].kind != MACD_DIV_BULLISH, "no false bullish on bearish fixture");
    }
    CHECK(bear >= 1, "bearish divergence found");

    /* Trend that keeps accelerating: lower lows WITH lower MACD -> no bullish divergence. */
    double acc[200]; size_t an = 0;
    for (int i = 0; i < 40; i++) acc[an++] = 100.0;
    for (int leg = 0; leg < 4; leg++) {
        double start = acc[an - 1];
        for (int i = 1; i <= 10; i++) acc[an++] = start - (0.5 + leg * 0.5) * i;
        start = acc[an - 1];
        for (int i = 1; i <= 4; i++) acc[an++] = start + 0.3 * i;
    }
    k = macd_divergence_detect(acc, an, &cfg, ev, 16);
    int abull = 0;
    for (int i = 0; i < k; i++) if (ev[i].kind == MACD_DIV_BULLISH) abull++;
    CHECK(abull == 0, "accelerating downtrend gives no bullish divergence");

    /* Signal lookup window. */
    macd_div_event one = { MACD_DIV_BULLISH, 10, 30, 33, 0, 0, 0, 0 };
    CHECK(macd_divergence_signal_at(&one, 1, 32, 5) == MACD_DIV_NONE, "not before confirm");
    CHECK(macd_divergence_signal_at(&one, 1, 33, 5) == MACD_DIV_BULLISH, "at confirm");
    CHECK(macd_divergence_signal_at(&one, 1, 37, 5) == MACD_DIV_BULLISH, "inside window");
    CHECK(macd_divergence_signal_at(&one, 1, 38, 5) == MACD_DIV_NONE, "window expired");

    /* Guards and capacity. */
    CHECK(macd_divergence_detect(NULL, n, &cfg, ev, 16) == -1, "NULL close");
    CHECK(macd_divergence_detect(p, 20, &cfg, ev, 16) == -1, "too short");
    CHECK(macd_divergence_detect(p, n, NULL, ev, 16) >= 1, "NULL cfg uses defaults");
    CHECK(macd_divergence_detect(p, n, &cfg, NULL, 0) == 0, "count-only with zero capacity");

    if (fails) { printf("macd divergence: %d failure(s)\n", fails); return 1; }
    printf("macd divergence: ok\n");
    return 0;
}
