/* Parabolic SAR implementation with dynamic acceleration factor.
 * Freestanding C11, no external dependencies.
 * The state struct holds the current SAR, extreme point (EP),
 * acceleration factor (AF), step increment, maximum AF, and trend direction.
 */

struct parabolic_sar_state {
    double sar;        /* Current SAR value */
    double ep;         /* Extreme point (highest high in uptrend, lowest low in downtrend) */
    double af;         /* Current acceleration factor */
    double step;       /* Increment added to AF on each new extreme */
    double max_af;     /* Maximum acceleration factor */
    int    is_uptrend; /* 1 if uptrend, 0 if downtrend */
};

/* Initialise the SAR state.
 * start_price: initial price (used as SAR)
 * start_ep:    initial extreme point (high for uptrend, low for downtrend)
 * start_af:    initial acceleration factor (typically 0.02)
 * step:        increment to AF on new extreme (typically 0.02)
 * max_af:      maximum acceleration factor (typically 0.2)
 * uptrend:     non-zero for uptrend, zero for downtrend
 */
static inline void parabolic_sar_init(struct parabolic_sar_state *st,
                                      double start_price,
                                      double start_ep,
                                      double start_af,
                                      double step,
                                      double max_af,
                                      int uptrend)
{
    st->sar = start_price;
    st->ep = start_ep;
    st->af = start_af;
    st->step = step;
    st->max_af = max_af;
    st->is_uptrend = uptrend ? 1 : 0;
}

/* Update SAR state with a new price.
 * price: latest price (typically closing price)
 * Returns the updated SAR value.
 */
static inline double parabolic_sar_update(struct parabolic_sar_state *st, double price)
{
    /* Calculate tentative SAR */
    double new_sar = st->sar + st->af * (st->ep - st->sar);

    if (st->is_uptrend) {
        /* In uptrend, SAR cannot be above the two previous lows */
        if (price < new_sar) {
            /* Trend reversal */
            st->is_uptrend = 0;
            st->sar = st->ep;          /* SAR becomes previous EP */
            st->ep = price;            /* New EP is the low */
            st->af = st->step;         /* Reset AF */
            return st->sar;
        }
        /* Update EP and AF if new high */
        if (price > st->ep) {
            st->ep = price;
            if (st->af + st->step <= st->max_af) {
                st->af += st->step;
            }
        }
    } else {
        /* Downtrend: SAR cannot be below the two previous highs */
        if (price > new_sar) {
            /* Trend reversal */
            st->is_uptrend = 1;
            st->sar = st->ep;
            st->ep = price;
            st->af = st->step;
            return st->sar;
        }
        /* Update EP and AF if new low */
        if (price < st->ep) {
            st->ep = price;
            if (st->af + st->step <= st->max_af) {
                st->af += st->step;
            }
        }
    }

    /* Clamp SAR to not cross EP */
    if (st->is_uptrend && new_sar > st->ep) new_sar = st->ep;
    if (!st->is_uptrend && new_sar < st->ep) new_sar = st->ep;

    st->sar = new_sar;
    return st->sar;
}

/* Expose the state struct and functions for external use */
/* The header can be generated separately; this file provides the core logic. */
/* End of Parabolic SAR implementation */
