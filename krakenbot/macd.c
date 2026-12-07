#include <stdint.h>

static double ema(double p, double prev, double a) { return p*a + prev*(1-a); }

double macd(double price, double *fast, double *slow, double *sig, double af, double as, double asig) {
    *fast = ema(price, *fast, af);
    *slow = ema(price, *slow, as);
    double mac = *fast - *slow;
    *sig = ema(mac, *sig, asig);
    return mac - *sig;
}
