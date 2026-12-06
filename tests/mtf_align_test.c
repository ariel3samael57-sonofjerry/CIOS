/* Host test for src/paper/krakenbot/mtf_align.c (job #2549). */
#include <stdio.h>
#include <string.h>
#include "../src/paper/krakenbot/mtf_align.h"

static int fails;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

#define N 96   /* 8 hours of 5m bars */
int main(void) {
    int64_t ts[N];
    double up[N], dn[N];
    for (int i = 0; i < N; i++) {
        ts[i] = 1700000000 - (1700000000 % 3600) + 300 * i;  /* hour-aligned start */
        up[i] = 100.0 + i;          /* steady uptrend */
        dn[i] = 200.0 - i;          /* steady downtrend */
    }
    signed char d15[N], d1h[N], dd[N];
    long n15 = mtf_direction(ts, up, N, 900, 3, 0.0, d15);
    long n1h = mtf_direction(ts, up, N, 3600, 2, 0.0, d1h);
    CHECK(n15 == N / 3 - 1, "15m completed=%ld", n15);
    CHECK(n1h == 7, "1h completed=%ld", n1h);
    /* Warm-up: nothing known during the first 1h bucket. */
    for (int i = 0; i < 12; i++) CHECK(d1h[i] == 0, "1h warmup %d", i);
    /* Uptrend later on: both up. */
    CHECK(d15[N - 1] == 1 && d1h[N - 1] == 1, "uptrend dirs %d %d", d15[N - 1], d1h[N - 1]);
    mtf_direction(ts, dn, N, 900, 3, 0.0, dd);
    CHECK(dd[N - 1] == -1, "downtrend dir");

    /* Causality: changing bars of the CURRENT bucket never changes dir there. */
    double alt[N];
    memcpy(alt, up, sizeof alt);
    for (int i = 84; i < N; i++) alt[i] = 1.0;     /* last 1h bucket crashes */
    signed char a1h[N];
    mtf_direction(ts, alt, N, 3600, 2, 0.0, a1h);
    for (int i = 0; i < N; i++) CHECK(a1h[i] == d1h[i], "lookahead at %d", i);

    /* Tolerance: a tiny drift is flat at tol 5%. */
    double flat[N];
    for (int i = 0; i < N; i++) flat[i] = 100.0 + 0.001 * i;
    signed char df[N];
    mtf_direction(ts, flat, N, 900, 3, 0.05, df);
    CHECK(df[N - 1] == 0, "flat under tol");

    /* Alignment + report. */
    mtf_view v = {2, {d15, d1h}};
    int opp = -1;
    CHECK(mtf_agree(&v, N - 1, 1, &opp) == 2 && opp == 0, "long agrees");
    CHECK(mtf_agree(&v, N - 1, -1, &opp) == 0 && opp == 2, "short against");
    mtf_report r;
    mtf_report_reset(&r);
    CHECK(mtf_report_add(&r, &v, N - 1, 1, 0.02) == MTF_ALIGNED, "aligned");
    CHECK(mtf_report_add(&r, &v, N - 1, -1, -0.01) == MTF_AGAINST, "against");
    CHECK(mtf_report_add(&r, &v, 5, 1, 0.005) == MTF_MIXED, "warm-up trade is mixed");
    CHECK(r.trades[MTF_ALIGNED] == 1 && r.wins[MTF_ALIGNED] == 1 && r.trades[MTF_AGAINST] == 1, "counts");
    char buf[160];
    int w = mtf_report_format(&r, buf, sizeof buf);
    CHECK(w > 0 && strstr(buf, "aligned n=1 win=100.0%") && strstr(buf, "against n=1 win=0.0%"), "format: %s", buf);
    char tiny[8];
    CHECK(mtf_report_format(&r, tiny, sizeof tiny) == w && strlen(tiny) == 7, "truncation safe");

    /* Guards. */
    CHECK(mtf_direction(ts, up, N, 0, 3, 0.0, d15) == -1, "tf 0");
    int64_t back[3] = {300, 200, 100};
    double c3[3] = {1, 2, 3};
    signed char d3[3];
    CHECK(mtf_direction(back, c3, 3, 60, 1, 0.0, d3) == -1, "non-monotonic ts");
    CHECK(mtf_report_add(&r, &v, 0, 0, 1.0) == -1, "bad side");

    if (fails) { printf("mtf align: %d failure(s)\n", fails); return 1; }
    printf("mtf align: ok\n");
    return 0;
}
