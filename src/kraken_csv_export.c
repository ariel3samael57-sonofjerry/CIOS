/* SPDX-License-Identifier: MIT */
/* CSV export for Kraken bot backtest trade logs */

#include <stddef.h>
#include <stdio.h>

/* Trade record structure used in backtests */
struct trade {
    unsigned long long timestamp; /* Unix epoch milliseconds */
    double price;                 /* Trade price */
    double volume;                /* Trade volume */
    char side;                    /* 'B' for buy, 'S' for sell */
};

/* Export an array of trades to a CSV string.
 * Returns a pointer to a static buffer containing the CSV data.
 * The buffer is overwritten on each call.
 */
char *kraken_export_csv(const struct trade *trades, size_t count)
{
    /* Static buffer large enough for typical backtest output */
    static char buf[65536];
    char *p = buf;
    size_t remaining = sizeof(buf);
    int n;

    /* CSV header */
    n = snprintf(p, remaining, "timestamp,price,volume,side\n");
    if ((size_t)n >= remaining) return buf;
    p += n;
    remaining -= (size_t)n;

    for (size_t i = 0; i < count; ++i) {
        const struct trade *t = &trades[i];
        n = snprintf(p, remaining,
                     "%llu,%.8g,%.8g,%c\n",
                     t->timestamp,
                     t->price,
                     t->volume,
                     t->side);
        if ((size_t)n >= remaining) break;
        p += n;
        remaining -= (size_t)n;
    }

    return buf;
}

