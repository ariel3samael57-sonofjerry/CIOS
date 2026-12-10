#include "channel.h"

double keltner_atr_hybrid(double price, double atr, double mult) {
    static double ema = 0;
    ema = ema ? 0.9*ema + 0.1*price : price;
    return ema + mult * atr;
}
