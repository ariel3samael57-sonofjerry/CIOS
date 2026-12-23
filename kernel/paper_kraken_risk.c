/* Freestanding C11 - Paper Kraken position sizing under risk limits */

typedef unsigned long long uint64_t;
typedef long long int64_t;

#define BASIS_POINTS_MAX 10000ULL

typedef struct {
    uint64_t balance;          /* Total paper balance in base/quote units */
    uint64_t max_risk_bps;     /* Maximum risk per trade in basis points (e.g. 200 = 2%) */
    uint64_t max_position_bps; /* Maximum absolute position size in basis points of balance */
} paper_risk_limits_t;

/*
 * Calculate safe position size (in base units) under strict risk parameters:
 * - entry_price and stop_loss must be positive.
 * - Risk per unit = |entry_price - stop_loss|
 * - Maximum loss allowed = balance * max_risk_bps / 10000
 * - Max units by risk = allowed loss / risk per unit
 * - Max units by balance cap = (balance * max_position_bps / 10000) / entry_price
 * Returns 0 if parameters are invalid or risk cannot be computed safely.
 */
uint64_t paper_kraken_calc_size(const paper_risk_limits_t *limits,
                                uint64_t entry_price,
                                uint64_t stop_loss) {
    if (!limits || entry_price == 0 || stop_loss == 0 || entry_price == stop_loss) {
        return 0;
    }
    if (limits->max_risk_bps == 0 || limits->max_risk_bps > BASIS_POINTS_MAX) {
        return 0;
    }
    if (limits->max_position_bps == 0 || limits->max_position_bps > BASIS_POINTS_MAX) {
        return 0;
    }

    uint64_t risk_per_unit = (entry_price > stop_loss)
                             ? (entry_price - stop_loss)
                             : (stop_loss - entry_price);

    /* Max allowable loss in quote currency units */
    uint64_t max_loss = (limits->balance * limits->max_risk_bps) / BASIS_POINTS_MAX;
    uint64_t size_by_risk = max_loss / risk_per_unit;

    /* Absolute position cap in quote units divided by price */
    uint64_t max_notional = (limits->balance * limits->max_position_bps) / BASIS_POINTS_MAX;
    uint64_t size_by_cap = max_notional / entry_price;

    return (size_by_risk < size_by_cap) ? size_by_risk : size_by_cap;
}

/* Unit test runner for risk-limited sizing (freestanding: returns 0 on success) */
int test_paper_kraken_risk_limits(void) {
    paper_risk_limits_t limits = {
        .balance = 1000000ULL,       /* $10,000.00 with 2 implied decimals */
        .max_risk_bps = 100ULL,      /* 1% risk ($100.00) */
        .max_position_bps = 2500ULL  /* 25% max position ($2,500.00) */
    };

    /* Long trade: entry 100, stop 95 -> risk 5 per unit.
     * max_loss = 10,000 / 5 = 2,000 units.
     * max_notional = 250,000 / 100 = 2,500 units.
     * Expected size = 2,000. */
    uint64_t size = paper_kraken_calc_size(&limits, 100ULL, 95ULL);
    if (size != 2000ULL) return 1;

    /* Tight stop: entry 100, stop 99 -> risk 1 per unit.
     * max_loss = 10,000 / 1 = 10,000 units.
     * max_notional cap triggers: 250,000 / 100 = 2,500 units.
     * Expected size = 2,500. */
    size = paper_kraken_calc_size(&limits, 100ULL, 99ULL);
    if (size != 2500ULL) return 2;

    /* Invalid params check: zero price or equal stop */
    if (paper_kraken_calc_size(&limits, 0, 95ULL) != 0) return 3;
    if (paper_kraken_calc_size(&limits, 100ULL, 100ULL) != 0) return 4;

    return 0;
}
