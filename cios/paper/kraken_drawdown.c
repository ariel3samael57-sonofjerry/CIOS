#include <stdint.h>
#include <stddef.h>

typedef struct {
    double equity;
    int64_t timestamp;
} EquityPoint;

typedef struct {
    int64_t start_ts;
    int64_t end_ts;
    double max_drawdown;
} DrawdownRecovery;

int cios_kraken_drawdown_recover(const EquityPoint *points, size_t n, DrawdownRecovery *out) {
    if (!points || n < 2 || !out) return -1;

    double peak = points[0].equity;
    double max_dd = 0.0;
    int64_t dd_start = points[0].timestamp;
    int64_t dd_end = points[0].timestamp;
    int in_dd = 0;

    for (size_t i = 1; i < n; i++) {
        if (points[i].equity > peak) {
            if (in_dd) {
                dd_end = points[i].timestamp;
                in_dd = 0;
            }
            peak = points[i].equity;
        } else {
            double dd = (peak - points[i].equity) / peak;
            if (dd > max_dd) {
                max_dd = dd;
                if (!in_dd) {
                    dd_start = points[i-1].timestamp;
                    in_dd = 1;
                }
                dd_end = points[i].timestamp;
            }
        }
    }

    if (in_dd) {
        dd_end = points[n-1].timestamp;
    }

    out->start_ts = dd_start;
    out->end_ts = dd_end;
    out->max_drawdown = max_dd;
    return 0;
}
