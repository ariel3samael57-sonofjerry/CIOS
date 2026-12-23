#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    double atr;
    double multiplier;
} VolStopInput;

typedef struct {
    double stop_price;
    bool valid;
} VolStopOutput;

VolStopOutput cios_vol_stop(const VolStopInput *in) {
    VolStopOutput out = {0.0, false};
    if (!in) return out;
    if (in->price <= 0.0 || in->atr <= 0.0 || in->multiplier <= 0.0) return out;
    double width = in->atr * in->multiplier;
    double stop = in->price - width;
    if (stop <= 0.0) return out;
    out.stop_price = stop;
    out.valid = true;
    return out;
}

#ifdef CIOS_TEST
#include <assert.h>
int main(void) {
    VolStopInput in = {100.0, 2.0, 3.0};
    VolStopOutput out = cios_vol_stop(&in);
    assert(out.valid);
    assert(out.stop_price == 94.0);

    in.atr = 0.0;
    out = cios_vol_stop(&in);
    assert(!out.valid);

    in.atr = 2.0;
    in.price = 1.0;
    in.multiplier = 10.0;
    out = cios_vol_stop(&in);
    assert(!out.valid);

    return 0;
}
#endif
