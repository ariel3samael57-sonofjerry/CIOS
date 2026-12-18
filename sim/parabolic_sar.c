#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double af;           /* acceleration factor */
    double af_max;       /* maximum acceleration factor */
    double af_step;      /* acceleration factor step */
    double sar;          /* current SAR value */
    double ep;           /* extreme point */
    bool   long_pos;     /* true = long, false = short */
    bool   initialized;  /* first valid SAR computed */
} psar_state_t;

static inline double psar_min(double a, double b) { return a < b ? a : b; }
static inline double psar_max(double a, double b) { return a > b ? a : b; }

void psar_init(psar_state_t *st, double af_start, double af_step, double af_max)
{
    st->af       = af_start;
    st->af_step  = af_step;
    st->af_max   = af_max;
    st->sar      = 0.0;
    st->ep       = 0.0;
    st->long_pos = true;
    st->initialized = false;
}

/* Returns new SAR value; caller updates trailing stop from this. */
double psar_update(psar_state_t *st, double high, double low, double close)
{
    if (!st->initialized) {
        st->sar = low;
        st->ep  = high;
        st->long_pos = true;
        st->initialized = true;
        return st->sar;
    }

    double prev_sar = st->sar;

    if (st->long_pos) {
        st->sar = prev_sar + st->af * (st->ep - prev_sar);
        st->sar = psar_min(st->sar, low);

        if (high > st->ep) {
            st->ep = high;
            st->af = psar_min(st->af + st->af_step, st->af_max);
        }

        if (low <= st->sar) {
            st->long_pos = false;
            st->sar = st->ep;
            st->ep = low;
            st->af = st->af_step;
        }
    } else {
        st->sar = prev_sar + st->af * (st->ep - prev_sar);
        st->sar = psar_max(st->sar, high);

        if (low < st->ep) {
            st->ep = low;
            st->af = psar_min(st->af + st->af_step, st->af_max);
        }

        if (high >= st->sar) {
            st->long_pos = true;
            st->sar = st->ep;
            st->ep = high;
            st->af = st->af_step;
        }
    }

    return st->sar;
}

bool psar_is_long(const psar_state_t *st) { return st->long_pos; }
double psar_current(const psar_state_t *st) { return st->sar; }
/* paper kraken parabolic sar trailing (sim only) */
double psar_step(double prev, double ep, double af) {
    double sar = prev + af * (ep - prev);
    if (sar > ep) sar = ep;
    return sar;
}
