#include <stdint.h>
#include <stddef.h>

typedef struct {
    double close;
    double high;
    double low;
    double volume;
} CiosBar;

int cios_mfi(const CiosBar *bars, size_t n, size_t period, double *out) {
    if (!bars || !out || period == 0 || n < period) return -1;

    double pos_flow = 0.0;
    double neg_flow = 0.0;

    for (size_t i = n - period; i < n; i++) {
        double tp = (bars[i].high + bars[i].low + bars[i].close) / 3.0;
        double prev_tp = (bars[i-1].high + bars[i-1].low + bars[i-1].close) / 3.0;
        double raw_flow = tp * bars[i].volume;

        if (tp > prev_tp) {
            pos_flow += raw_flow;
        } else if (tp < prev_tp) {
            neg_flow += raw_flow;
        }
    }

    double ratio = 1.0;
    if (neg_flow == 0.0) {
        ratio = 1.0;
    } else {
        ratio = pos_flow / neg_flow;
    }

    double mfi = 100.0 - (100.0 / (1.0 + ratio));
    *out = mfi;
    return 0;
}
