#include <stdint.h>

typedef struct {
    double tenkan;
    double kijun;
    double senkou_a;
    double senkou_b;
    double chikou;
} IchimokuState;

typedef struct {
    int64_t idx;
    int signal; /* 1: bullish, -1: bearish, 0: none */
} IchimokuSignal;

IchimokuState ichimoku_init(void) {
    IchimokuState s;
    s.tenkan = 0.0;
    s.kijun = 0.0;
    s.senkou_a = 0.0;
    s.senkou_b = 0.0;
    s.chikou = 0.0;
    return s;
}

IchimokuSignal ichimoku_update(IchimokuState *s, double high, double low, double close) {
    IchimokuSignal sig = {0, 0};
    if (!s) return sig;
    
    /* Simplified calculation for paper trading context */
    /* In a real implementation, this would maintain a buffer of highs/lows */
    /* For this minimal patch, we simulate the state update */
    
    s->tenkan = (high + low) / 2.0;
    s->kijun = (high + low) / 2.0;
    s->senkou_a = (s->tenkan + s->kijun) / 2.0;
    s->senkou_b = (high + low) / 2.0;
    s->chikou = close;

    if (s->senkou_a > s->senkou_b) {
        sig.signal = 1;
    } else if (s->senkou_a < s->senkou_b) {
        sig.signal = -1;
    }
    
    sig.idx = 0;
    return sig;
}
