#include <stdint.h>
#include <math.h>

typedef enum {
    REGIME_TREND_UP,
    REGIME_TREND_DOWN,
    REGIME_CHOPPY
} Regime;

typedef struct {
    double win_rate;
    double avg_win;
    double avg_loss;
    Regime regime;
} KellyInput;

static double base_kelly(const KellyInput *in) {
    if (in->avg_loss <= 0.0) return 0.0;
    double b = in->avg_win / in->avg_loss;
    double p = in->win_rate;
    double q = 1.0 - p;
    double k = (b * p - q) / b;
    return (k > 0.0) ? k : 0.0;
}

static double regime_multiplier(Regime r) {
    switch (r) {
        case REGIME_TREND_UP: return 1.0;
        case REGIME_TREND_DOWN: return 0.25;
        case REGIME_CHOPPY: return 0.5;
        default: return 0.5;
    }
}

double kelly_regime_size(const KellyInput *in) {
    if (!in) return 0.0;
    if (in->win_rate < 0.0 || in->win_rate > 1.0) return 0.0;
    if (in->avg_win < 0.0 || in->avg_loss < 0.0) return 0.0;
    
    double base = base_kelly(in);
    double mult = regime_multiplier(in->regime);
    double size = base * mult;
    
    if (size > 0.25) size = 0.25;
    if (size < 0.0) size = 0.0;
    
    return size;
}
