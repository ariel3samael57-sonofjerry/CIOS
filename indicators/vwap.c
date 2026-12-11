#include <stdint.h>
double cios_vwap(const double *price, const double *vol, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) { pv += price[i] * vol[i]; v += vol[i]; }
    return v > 0.0 ? pv / v : 0.0;
}
#include <stddef.h>

double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0;
    double v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}

double vwap(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, v = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        v += volumes[i];
    }
    return v > 0.0 ? pv / v : 0.0;
}
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double price;
    double volume;
} Trade;

double vwap(Trade *trades, int count) {
    double total_volume = 0.0;
    double total_price_volume = 0.0;

    for (int i = 0; i < count; i++) {
        total_volume += trades[i].volume;
        total_price_volume += trades[i].price * trades[i].volume;
    }

    if (total_volume == 0.0) {
        return 0.0;
    }

    return total_price_volume / total_volume;
}

int main() {
    Trade trades[] = {
        {1.2000, 100.0},
        {1.2020, 200.0},
        {1.2010, 150.0}
    };
    int count = sizeof(trades) / sizeof(trades[0]);
    printf("VWAP: %f\n", vwap(trades, count));
    return 0;
}
