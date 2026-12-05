#include <stdint.h>

typedef struct {
    int64_t price;
    int64_t macd_hist;
} macd_point_t;

typedef struct {
    int64_t start_idx;
    int64_t end_idx;
    int64_t price_low;
    int64_t hist_high;
} divergence_t;

int detect_macd_divergence(const macd_point_t *data, int64_t len, divergence_t *out) {
    if (data == 0 || len < 2 || out == 0) {
        return 0;
    }

    int64_t min_price = data[0].price;
    int64_t max_hist = data[0].macd_hist;
    int64_t min_idx = 0;
    int64_t max_idx = 0;

    for (int64_t i = 1; i < len; i++) {
        if (data[i].price < min_price) {
            min_price = data[i].price;
            min_idx = i;
        }
        if (data[i].macd_hist > max_hist) {
            max_hist = data[i].macd_hist;
            max_idx = i;
        }
    }

    if (min_idx < max_idx && min_price < data[max_idx].price && max_hist > data[min_idx].macd_hist) {
        out->start_idx = min_idx;
        out->end_idx = max_idx;
        out->price_low = min_price;
        out->hist_high = max_hist;
        return 1;
    }

    return 0;
}
