/* Paper-only Kraken slippage model unit test (freestanding C11) */

typedef unsigned long long uint64_t;
typedef long long int64_t;

/* Fixed-point scale 1e8 */
#define FP_SCALE 100000000ULL

/* Linear slippage model: exec_price = base_price * (1 +/- (impact_coef * order_qty / book_depth))
 * is_buy: 1 for buy (slippage increases price), 0 for sell (slippage decreases price).
 * All prices and quantities in fixed-point 1e8.
 */
static uint64_t paper_kraken_calc_slippage(uint64_t base_price, uint64_t order_qty,
                                          uint64_t book_depth, uint64_t impact_coef_bps,
                                          int is_buy)
{
    if (book_depth == 0 || order_qty == 0 || impact_coef_bps == 0) {
        return base_price;
    }

    /* delta = base_price * (order_qty / book_depth) * (impact_coef_bps / 10000) */
    uint64_t num = (base_price / 10000ULL) * impact_coef_bps;
    uint64_t delta = (num * order_qty) / book_depth;

    if (is_buy) {
        return base_price + delta;
    } else {
        if (delta >= base_price) {
            return 1ULL; /* non-zero floor */
        }
        return base_price - delta;
    }
}

int test_kraken_slippage_exec(void)
{
    uint64_t base = 50000ULL * FP_SCALE;      /* $50,000 */
    uint64_t depth = 100ULL * FP_SCALE;       /* 100 BTC book depth */
    uint64_t qty = 5ULL * FP_SCALE;           /* 5 BTC order (5% of depth) */
    uint64_t bps = 200ULL;                    /* 2% impact factor */

    /* Zero qty: no slippage */
    if (paper_kraken_calc_slippage(base, 0, depth, bps, 1) != base) {
        return -1;
    }

    /* Zero depth: fallback to base without div-by-zero */
    if (paper_kraken_calc_slippage(base, qty, 0, bps, 1) != base) {
        return -2;
    }

    /* Buy: delta = 50000 * 0.05 * 0.02 = $50 -> price = $50050 */
    uint64_t buy_price = paper_kraken_calc_slippage(base, qty, depth, bps, 1);
    if (buy_price != 50050ULL * FP_SCALE) {
        return -3;
    }

    /* Sell: price = $49950 */
    uint64_t sell_price = paper_kraken_calc_slippage(base, qty, depth, bps, 0);
    if (sell_price != 49950ULL * FP_SCALE) {
        return -4;
    }
    return 0;
}
