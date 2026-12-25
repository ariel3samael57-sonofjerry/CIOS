#include <stdio.h>
#include <stddef.h>
#include "indicators.h"

static int failures = 0;

#define CHECK(cond, msg) \
    do { \
        if (!(cond)) { \
            printf("FAIL: %s\n", msg); \
            failures++; \
        } \
    } while (0)

int main(void) {
    /* SMA edge cases */
    double data_sma[] = {1.0, 2.0, 3.0};
    double out_sma;
    int ret;

    /* period = 0 should be error */
    ret = sma(data_sma, 3, 0, &out_sma);
    CHECK(ret != 0, "SMA should fail on period 0");

    /* period > length should be error */
    ret = sma(data_sma, 3, 5, &out_sma);
    CHECK(ret != 0, "SMA should fail when period > length");

    /* EMA edge case: period = 1 should equal last price */
    ret = ema(data_sma, 3, 1, &out_sma);
    CHECK(ret == 0 && out_sma == data_sma[2], "EMA period 1 should equal last price");

    /* RSI edge cases */
    double out_rsi;
    /* zero length data */
    ret = rsi(data_sma, 0, 14, &out_rsi);
    CHECK(ret != 0, "RSI should fail on zero length");

    /* period = 0 should be error */
    ret = rsi(data_sma, 3, 0, &out_rsi);
    CHECK(ret != 0, "RSI should fail on period 0");

    if (failures == 0) {
        printf("All indicator edge case tests passed.\n");
        return 0;
    } else {
        return 1;
    }
}
