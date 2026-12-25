#include <stdint.h>
#include <math.h>

typedef struct {
    double atr;
    double risk_per_trade;
    double price;
} VolatilitySizingParams;

typedef struct {
    double size;
    double stop_distance;
} VolatilitySizingResult;

VolatilitySizingResult volatility_adjusted_size(const VolatilitySizingParams *p) {
    VolatilitySizingResult r = {0.0, 0.0};
    if (!p || p->atr <= 0.0 || p->price <= 0.0 || p->risk_per_trade <= 0.0) {
        return r;
    }
    r.stop_distance = p->atr;
    r.size = p->risk_per_trade / r.stop_distance;
    return r;
}

double volatility_adjusted_stop(const VolatilitySizingParams *p, double entry_price, int direction) {
    if (!p || p->atr <= 0.0) {
        return entry_price;
    }
    if (direction > 0) {
        return entry_price - p->atr;
    } else if (direction < 0) {
        return entry_price + p->atr;
    }
    return entry_price;
}

double volatility_adjusted_risk(const VolatilitySizingParams *p, double entry_price, double stop_price, int direction) {
    if (!p || p->atr <= 0.0) {
        return 0.0;
    }
    double diff = fabs(entry_price - stop_price);
    if (direction > 0 && stop_price >= entry_price) return 0.0;
    if (direction < 0 && stop_price <= entry_price) return 0.0;
    return diff;
}
