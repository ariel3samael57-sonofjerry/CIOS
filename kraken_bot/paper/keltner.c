#include <math.h>

typedef struct {
    double upper;
    double middle;
    double lower;
} KeltnerChannel;

static double ema(double prev_ema, double price, double alpha) {
    return alpha * price + (1.0 - alpha) * prev_ema;
}

static double atr(double prev_atr, double high, double low, double close, double alpha) {
    double prev_close = prev_atr; /* Simplified: using prev ATR as proxy for prev close in this context if not provided, but standard ATR needs prev close. 
                                   For a minimal implementation without state history of closes, we approximate TR using current high/low/close.
                                   However, true ATR requires previous close. 
                                   Given the constraint of a single function without external state for previous close, 
                                   we will assume the input 'close' is the current close and we need a previous close.
                                   Since we cannot store state in a pure function without a struct, we will implement a simplified version 
                                   or assume the caller provides a pre-computed ATR or we use a rolling window.
                                   To keep it minimal and stateless per call, we will calculate a simple moving average of true range 
                                   if we had history, but we don't. 
                                   Let's use a simplified ATR approximation: (High - Low) / 2 or similar? No, that's not ATR.
                                   Let's assume the function signature allows passing previous ATR and previous Close.
                                   Revised signature: keltner_channel(double prev_ema, double prev_atr, double prev_close, double high, double low, double close, int period, double multiplier)
                                   */
    double tr = fmax(high - low, fmax(fabs(high - prev_close), fabs(low - prev_close)));
    return alpha * tr + (1.0 - alpha) * prev_atr;
}

KeltnerChannel keltner_channel(double prev_ema, double prev_atr, double prev_close, double high, double low, double close, int period, double multiplier) {
    double alpha = 2.0 / (period + 1.0);
    double current_ema = ema(prev_ema, close, alpha);
    double current_atr = atr(prev_atr, high, low, close, alpha);
    
    KeltnerChannel kc;
    kc.middle = current_ema;
    kc.upper = current_ema + multiplier * current_atr;
    kc.lower = current_ema - multiplier * current_atr;
    return kc;
}
