#include <stdint.h>

double cios_vw_macd(double close, double vol, double ema_fast, double ema_slow, double signal) {
    static double vf = 0.0, vs = 0.0, sig = 0.0;
    double v = close * vol;
    vf = 0.2 * v + 0.8 * vf;
    vs = 0.05 * v + 0.95 * vs;
    double macd = vf - vs;
    sig = 0.1 * macd + 0.9 * sig;
    return macd - sig;
}
