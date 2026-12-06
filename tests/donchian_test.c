/* Host test for src/paper/krakenbot/donchian.c */
#include <stdio.h>
#include "../src/paper/krakenbot/donchian.h"

static int fails;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

int main(void) {
    /* Range 100-102 for 6 bars, then a breakout up, then a breakdown. */
    double h[9] = {101, 102, 101, 102, 101, 102, 104, 101, 99};
    double l[9] = {100, 100, 101, 100, 100, 101, 102, 99, 97};
    double c[9] = {100.5, 101, 101, 101, 100.5, 101.5, 103.5, 100, 98};
    double up[9], lo[9];
    CHECK(donchian_channel(h, l, 9, 3, up, lo) == 0, "channel rc");
    CHECK(up[2] == 0.0 && lo[2] == 0.0, "warmup");
    CHECK(up[3] == 102 && lo[3] == 100, "bar3 %f %f", up[3], lo[3]);
    CHECK(up[6] == 102 && lo[6] == 100, "bar6 band excludes bar 6: %f %f", up[6], lo[6]);

    donchian_config cfg;
    donchian_default_config(&cfg);
    cfg.period = 3;
    donchian_signal s[9];
    int n = donchian_breakouts(h, l, c, 9, &cfg, s);
    CHECK(s[6] == DONCHIAN_LONG, "breakout long at 6 (%d)", s[6]);
    CHECK(s[8] == DONCHIAN_SHORT, "breakdown short at 8 (%d)", s[8]);
    for (int i = 0; i < 6; i++) CHECK(s[i] == DONCHIAN_NONE, "no signal inside range at %d", i);
    CHECK(n == 2, "count %d", n);

    /* Buffer: 103.5 vs upper 102 clears 1% but not 2%. */
    cfg.buffer = 0.02;
    donchian_breakouts(h, l, c, 9, &cfg, s);
    CHECK(s[6] == DONCHIAN_NONE, "buffer blocks marginal breakout");
    cfg.buffer = 0.01;
    donchian_breakouts(h, l, c, 9, &cfg, s);
    CHECK(s[6] == DONCHIAN_LONG, "1%% buffer passes");

    /* Width filter: 2/101 ~ 2% channel is too narrow at min_width 5%. */
    cfg.buffer = 0.0;
    cfg.min_width = 0.05;
    CHECK(donchian_breakouts(h, l, c, 9, &cfg, s) == 0, "narrow channels filtered");

    /* Causality: a future spike never changes an earlier signal. */
    double c2[9];
    for (int i = 0; i < 9; i++) c2[i] = c[i];
    double h2[9];
    for (int i = 0; i < 9; i++) h2[i] = h[i];
    h2[8] = 500; c2[8] = 450;
    donchian_signal s2[9];
    cfg.min_width = 0.0;
    donchian_breakouts(h, l, c, 9, &cfg, s);
    donchian_breakouts(h2, l, c2, 9, &cfg, s2);
    for (int i = 0; i < 8; i++) CHECK(s[i] == s2[i], "lookahead at %d", i);

    CHECK(donchian_breakouts(NULL, l, c, 9, &cfg, s) == -1, "null guard");
    cfg.period = 0;
    CHECK(donchian_breakouts(h, l, c, 9, &cfg, s) == -1, "period guard");

    if (fails) { printf("donchian: %d failure(s)\n", fails); return 1; }
    printf("donchian: ok\n");
    return 0;
}
