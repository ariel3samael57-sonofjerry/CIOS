#include <stdint.h>

typedef struct {
    float close[100];
    float high[100];
    float low[100];
    int len;
} PaperData;

float stochastic_oscillator(const PaperData *d, int period) {
    if (!d || d->len < period || period <= 0) return 0.0f;
    
    int start = d->len - period;
    float highest = d->high[start];
    float lowest = d->low[start];
    
    for (int i = start + 1; i < d->len; i++) {
        if (d->high[i] > highest) highest = d->high[i];
        if (d->low[i] < lowest) lowest = d->low[i];
    }
    
    float range = highest - lowest;
    if (range == 0.0f) return 50.0f;
    
    float current_close = d->close[d->len - 1];
    return ((current_close - lowest) / range) * 100.0f;
}

int backtest_stochastic(const PaperData *d, int period, float overbought, float oversold) {
    if (!d || d->len < period || period <= 0) return 0;
    
    int signals = 0;
    for (int i = period; i < d->len; i++) {
        float highest = d->high[i - period];
        float lowest = d->low[i - period];
        
        for (int j = i - period + 1; j < i; j++) {
            if (d->high[j] > highest) highest = d->high[j];
            if (d->low[j] < lowest) lowest = d->low[j];
        }
        
        float range = highest - lowest;
        if (range == 0.0f) continue;
        
        float k = ((d->close[i - 1] - lowest) / range) * 100.0f;
        if (k < oversold || k > overbought) signals++;
    }
    return signals;
}
