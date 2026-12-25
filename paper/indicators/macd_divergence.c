#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double ema12;
    double ema26;
    double macd;
    double signal;
    double histogram;
    bool initialized;
} MacdState;

typedef struct {
    double price;
    double macd;
    bool is_high;
} Pivot;

typedef struct {
    MacdState state;
    Pivot price_pivots[4];
    Pivot macd_pivots[4];
    int price_count;
    int macd_count;
    int last_price_idx;
    int last_macd_idx;
    bool divergence_detected;
    bool is_bullish;
} MacdDivergenceDetector;

void macd_divergence_init(MacdDivergenceDetector *d) {
    d->state.ema12 = 0.0;
    d->state.ema26 = 0.0;
    d->state.macd = 0.0;
    d->state.signal = 0.0;
    d->state.histogram = 0.0;
    d->state.initialized = false;
    d->price_count = 0;
    d->macd_count = 0;
    d->last_price_idx = -1;
    d->last_macd_idx = -1;
    d->divergence_detected = false;
    d->is_bullish = false;
}

static void update_ema(double *ema, double price, double alpha) {
    if (*ema == 0.0) {
        *ema = price;
    } else {
        *ema = alpha * price + (1.0 - alpha) * *ema;
    }
}

static void check_pivot(const double *arr, int len, int idx, bool *is_pivot, bool high) {
    if (idx < 1 || idx >= len - 1) {
        *is_pivot = false;
        return;
    }
    if (high) {
        *is_pivot = (arr[idx] > arr[idx-1]) && (arr[idx] > arr[idx+1]);
    } else {
        *is_pivot = (arr[idx] < arr[idx-1]) && (arr[idx] < arr[idx+1]);
    }
}

void macd_divergence_update(MacdDivergenceDetector *d, double price) {
    double alpha12 = 2.0 / (12.0 + 1.0);
    double alpha26 = 2.0 / (26.0 + 1.0);
    double alpha_sig = 2.0 / (9.0 + 1.0);

    if (!d->state.initialized) {
        d->state.ema12 = price;
        d->state.ema26 = price;
        d->state.macd = 0.0;
        d->state.signal = 0.0;
        d->state.histogram = 0.0;
        d->state.initialized = true;
    } else {
        update_ema(&d->state.ema12, price, alpha12);
        update_ema(&d->state.ema26, price, alpha26);
        d->state.macd = d->state.ema12 - d->state.ema26;
        d->state.signal = alpha_sig * d->state.macd + (1.0 - alpha_sig) * d->state.signal;
        d->state.histogram = d->state.macd - d->state.signal;
    }

    d->divergence_detected = false;

    if (d->price_count < 4) {
        d->price_pivots[d->price_count].price = price;
        d->price_pivots[d->price_count].macd = d->state.macd;
        d->price_count++;
    } else {
        for (int i = 0; i < 3; i++) {
            d->price_pivots[i] = d->price_pivots[i+1];
        }
        d->price_pivots[3].price = price;
        d->price_pivots[3].macd = d->state.macd;
    }

    if (d->macd_count < 4) {
        d->macd_pivots[d->macd_count].price = price;
        d->macd_pivots[d->macd_count].macd = d->state.macd;
        d->macd_count++;
    } else {
        for (int i = 0; i < 3; i++) {
            d->macd_pivots[i] = d->macd_pivots[i+1];
        }
        d->macd_pivots[3].price = price;
        d->macd_pivots[3].macd = d->state.macd;
    }

    if (d->price_count >= 2 && d->macd_count >= 2) {
        double p1 = d->price_pivots[d->price_count-2].price;
        double p2 = d->price_pivots[d->price_count-1].price;
        double m1 = d->macd_pivots[d->macd_count-2].macd;
        double m2 = d->macd_pivots[d->macd_count-1].macd;

        if (p2 < p1 && m2 > m1) {
            d->divergence_detected = true;
            d->is_bullish = true;
        } else if (p2 > p1 && m2 < m1) {
            d->divergence_detected = true;
            d->is_bullish = false;
        }
    }
}

bool macd_divergence_is_bullish(const MacdDivergenceDetector *d) {
    return d->divergence_detected && d->is_bullish;
}

bool macd_divergence_is_bearish(const MacdDivergenceDetector *d) {
    return d->divergence_detected && !d->is_bullish;
}
