/* Host test for src/paper/krakenbot/cci.c */
#include <math.h>
#include <stdio.h>
#include "../src/paper/krakenbot/cci.h"

static int fails;
#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FAIL %s:%d ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

int main(void) {
    /* Hand-computed: period 3, TP = close when high = low = close. */
    double c[5] = {1, 2, 3, 4, 10};
    double out[5];
    long first = cci_compute(c, c, c, 5, 3, out);
    CHECK(first == 2, "first=%ld", first);
    CHECK(out[0] == 0.0 && out[1] == 0.0, "warmup not zero");
    /* bar 2: TP 1,2,3 sma 2 dev 2/3 -> (3-2)/(0.015*2/3) = 100 */
    CHECK(fabs(out[2] - 100.0) < 1e-9, "bar2=%f", out[2]);
    /* bar 4: TP 3,4,10 sma 17/3 dev (8/3+5/3+13/3)/3 = 26/9 -> (10-17/3)/(0.015*26/9) */
    double want = (10.0 - 17.0 / 3.0) / (0.015 * 26.0 / 9.0);
    CHECK(fabs(out[4] - want) < 1e-9, "bar4=%f want %f", out[4], want);

    /* Flat series: zero mean deviation -> 0, not NaN/inf. */
    double f[6] = {5, 5, 5, 5, 5, 5}, fo[6];
    CHECK(cci_compute(f, f, f, 6, 4, fo) == 3, "flat rc");
    for (int i = 0; i < 6; i++) CHECK(fo[i] == 0.0, "flat out[%d]=%f", i, fo[i]);

    /* Causality: changing a future bar never changes earlier values. */
    double a[8] = {1, 3, 2, 5, 4, 6, 5, 7}, b[8], oa[8], ob[8];
    for (int i = 0; i < 8; i++) b[i] = a[i];
    b[7] = 100.0;
    cci_compute(a, a, a, 8, 4, oa);
    cci_compute(b, b, b, 8, 4, ob);
    for (int i = 0; i < 7; i++) CHECK(oa[i] == ob[i], "lookahead at %d", i);

    /* Signals. */
    double s[4] = {-150, -90, 120, 80};
    CHECK(cci_signal_at(s, 4, 1, 100) == CCI_SIG_LONG, "long cross");
    CHECK(cci_signal_at(s, 4, 2, 100) == CCI_SIG_NONE, "no cross up through +100 is not a signal");
    CHECK(cci_signal_at(s, 4, 3, 100) == CCI_SIG_SHORT, "short cross");
    CHECK(cci_signal_at(s, 4, 0, 100) == CCI_SIG_NONE, "i=0");

    /* Guards. */
    CHECK(cci_compute(NULL, c, c, 5, 3, out) == -1, "null");
    CHECK(cci_compute(c, c, c, 2, 3, out) == -1, "n<period");
    CHECK(cci_compute(c, c, c, 5, 1, out) == -1, "period<2");

    if (fails) { printf("cci: %d failure(s)\n", fails); return 1; }
    printf("cci: ok\n");
    return 0;
}
