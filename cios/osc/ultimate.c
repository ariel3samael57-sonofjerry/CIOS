#include <stdint.h>
#include <stddef.h>

typedef struct {
    double avg7;
    double avg14;
    double avg28;
    double prev_avg7;
    double prev_avg14;
    double prev_avg28;
    int initialized;
} UOState;

static double avg_price(const double *prices, size_t n, size_t offset) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += prices[offset + i];
    }
    return sum / (double)n;
}

static double avg_range(const double *prices, size_t n, size_t offset) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double high = prices[offset + i];
        double low = prices[offset + i];
        if (i > 0) {
            if (prices[offset + i - 1] > high) high = prices[offset + i - 1];
            if (prices[offset + i - 1] < low) low = prices[offset + i - 1];
        }
        double range = high - low;
        if (range < 0.0) range = 0.0;
        sum += range;
    }
    return sum / (double)n;
}

int uo_update(UOState *s, const double *prices, size_t len) {
    if (!s || !prices || len < 29) return -1;
    
    size_t idx = len - 1;
    
    double avg7 = avg_price(prices, 7, idx - 6);
    double avg14 = avg_price(prices, 14, idx - 13);
    double avg28 = avg_price(prices, 28, idx - 27);
    
    double range7 = avg_range(prices, 7, idx - 6);
    double range14 = avg_range(prices, 14, idx - 13);
    double range28 = avg_range(prices, 28, idx - 27);
    
    double bp7 = (prices[idx] - prices[idx - 6]) / range7;
    double bp14 = (prices[idx] - prices[idx - 13]) / range14;
    double bp28 = (prices[idx] - prices[idx - 27]) / range28;
    
    if (s->initialized) {
        s->prev_avg7 = s->avg7;
        s->prev_avg14 = s->avg14;
        s->prev_avg28 = s->avg28;
    }
    
    s->avg7 = avg7;
    s->avg14 = avg14;
    s->avg28 = avg28;
    s->initialized = 1;
    
    double uo = (4.0 * bp7 + 2.0 * bp14 + 1.0 * bp28) / 7.0;
    uo *= 100.0;
    
    return (int)(uo * 100.0);
}
