#include <stdint.h>
#include <stddef.h>

typedef struct {
    double high;
    double low;
    double close;
    double volume;
} OHLCV;

double chaikin_money_flow(const OHLCV *data, size_t n, int period) {
    if (n < (size_t)period || period <= 0) {
        return 0.0;
    }

    double sum_mfv = 0.0;
    double sum_vol = 0.0;

    for (size_t i = n - (size_t)period; i < n; i++) {
        double range = data[i].high - data[i].low;
        double mfv = 0.0;

        if (range > 0.0) {
            mfv = ((data[i].close - data[i].low) - (data[i].high - data[i].close)) / range;
        }

        sum_mfv += mfv * data[i].volume;
        sum_vol += data[i].volume;
    }

    if (sum_vol == 0.0) {
        return 0.0;
    }

    return sum_mfv / sum_vol;
}

int chaikin_money_flow_signal(const OHLCV *data, size_t n, int period, double threshold) {
    double cmf = chaikin_money_flow(data, n, period);

    if (cmf > threshold) {
        return 1;
    } else if (cmf < -threshold) {
        return -1;
    }

    return 0;
}
