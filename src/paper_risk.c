/* paper_risk.c - Risk module for paper trading experiments
 *
 * Provides a maximum drawdown penalty term used in risk-adjusted scoring.
 * The implementation is freestanding C11, suitable for x86_64/aarch64/riscv64
 * without reliance on the C standard library.
 */

/* Compute the maximum drawdown of an equity curve and apply a penalty factor.
 *
 * Parameters:
 *   equity - pointer to an array of equity values (monotonically increasing
 *            or fluctuating over time). Must contain at least one element.
 *   n      - number of elements in the equity array.
 *   factor - penalty multiplier applied to the max drawdown (e.g., 0.5).
 *
 * Returns:
 *   factor * max_drawdown, where max_drawdown is the greatest relative
 *   decline from a historical peak to a subsequent trough.
 *
 * If n is zero, the function returns 0.0.
 */
double max_drawdown_penalty(const double *equity, unsigned long n, double factor)
{
    if (n == 0 || equity == (void*)0) {
        return 0.0;
    }

    double peak = equity[0];
    double max_dd = 0.0;

    for (unsigned long i = 1; i < n; ++i) {
        double cur = equity[i];
        if (cur > peak) {
            peak = cur;
        } else if (peak > 0.0) {
            double dd = (peak - cur) / peak;
            if (dd > max_dd) {
                max_dd = dd;
            }
        }
    }

    return factor * max_dd;
}
#include <stdint.h>
    if (f < 0.0) f = 0.0;
    if (f > 1.0) f = 1.0;
    return cur + (tgt - cur) * f;
}
double paper_scale_position(double cur, double tgt, double f) {

int paper_risk_max_dd_duration(double peak, double current, uint32_t bars, uint32_t limit) {
    if (current < peak) {
        if (bars > limit) return 0;
    }
    return 1;
}
#include <stdint.h>

int paper_risk_max_leverage(uint32_t lev, uint32_t max_lev) {
    if (lev > max_lev) {
        return 0;
    }
    return 1;
}
#include <stdint.h>

/* paper-only Monte-Carlo position sizing */
uint32_t paper_mc_size(uint32_t equity, uint32_t risk_pct, uint32_t sims) {
    uint64_t sum = 0;
    for (uint32_t i = 0; i < sims; i++) {
        uint32_t loss = (equity * risk_pct) / 100;
        sum += loss;
    }
    return (uint32_t)(sum / sims);
}

double paper_sim_max_dd(double equity, double peak, double cap) {
    if (peak <= 0.0) return equity;
    double dd = (peak - equity) / peak;
    if (dd > cap) return peak * (1.0 - cap);
    return equity;
}

double paper_corr_limit(double corr, double pos, double max_exposure) {
    if (corr < 0.0) corr = 0.0;
    if (corr > 1.0) corr = 1.0;
    double factor = 1.0 - (corr * 0.6);
    if (factor < 0.3) factor = 0.3;
    double limit = pos * factor;
    if (limit > max_exposure) limit = max_exposure;
    return limit;
}

uint64_t paper_leverage_cap(uint64_t requested, uint64_t max_lev) {
    if (max_lev == 0 || requested == 0) return 0;
    if (requested > max_lev) return max_lev;
    return requested;
}
#include <stdint.h>

typedef struct {
    int64_t max_dd_duration;
    int64_t cur_dd_duration;
    int64_t peak_equity;
} paper_risk;

void paper_risk_update(paper_risk *r, int64_t equity) {
    if (equity > r->peak_equity) {
        r->peak_equity = equity;
        r->cur_dd_duration = 0;
    } else {
        r->cur_dd_duration++;
        if (r->cur_dd_duration > r->max_dd_duration)
            r->max_dd_duration = r->cur_dd_duration;
    }
}
#include <stdint.h>

int32_t paper_scale_position(int32_t current, int32_t delta, int32_t max_leverage) {
    if (delta == 0) return current;
    int32_t scaled = current + (delta / 2);
    if (scaled > max_leverage) scaled = max_leverage;
    if (scaled < -max_leverage) scaled = -max_leverage;
    return scaled;
}
double paper_risk_mae(double entry, double low) {
    if (low < entry) {
uint32_t paper_dynamic_leverage_cap(double exposure, double volatility) {
    if (volatility <= 0.0) return 100;
    double cap = 50.0 / volatility;
    if (exposure > 1.0) cap *= 0.8;
    if (cap > 200.0) cap = 200.0;
    if (cap < 5.0) cap = 5.0;
    return (uint32_t)cap;
}

        return entry - low;
    }
    return 0.0;
}
#include <stdint.h>

bool paper_max_drawdown_check(double drawdown, double limit) {
    if (drawdown > limit) {
        return false;
    }
    return true;
}

/* paper-only Kelly stub; no mainnet, no secrets */
double paper_kelly_size(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
double paper_risk_max_dd_duration(const double *equity, size_t n) {
  double max_dur = 0, cur = 0, peak = equity[0];
  for (size_t i = 1; i < n; ++i) {
    if (equity[i] > peak) peak = equity[i], cur = 0;
    else if ((cur += 1) > max_dur) max_dur = cur;
  }
  return max_dur;
}
#include <stdint.h>

/* paper-only conditional VaR estimator */
double cios_paper_cvar(const double *returns, uint32_t n, double alpha) {
    if (!returns || n == 0 || alpha <= 0.0 || alpha >= 1.0) return 0.0;
    double sum = 0.0; uint32_t cnt = 0;
    for (uint32_t i = 0; i < n; i++) if (returns[i] < 0.0) { sum += returns[i]; cnt++; }
    return (cnt > 0) ? (sum / cnt) * (1.0 / alpha) : 0.0;
}
#include <stdbool.h>

bool paper_drawdown_guard(double equity, double peak, double max_dd) {
    if (peak <= 0.0) return false;
    double dd = (peak - equity) / peak;
    return dd > max_dd;
}

typedef struct {
    double peak;
    double max_dd;
} prisk_t;

void prisk_init(prisk_t *r, double start) {
    r->peak = start;
    r->max_dd = 0.0;
}

void prisk_update(prisk_t *r, double eq) {
    if (eq > r->peak) r->peak = eq;
    double d = (r->peak - eq) / r->peak;
    if (d > r->max_dd) r->max_dd = d;
}

typedef struct {
    double max_adverse_excursion;
    double entry_price;
} paper_risk_t;

void paper_risk_init(paper_risk_t *pr, double entry) {
    pr->entry_price = entry;
    pr->max_adverse_excursion = 0.0;
}

void paper_risk_update(paper_risk_t *pr, double current) {
    double adverse = pr->entry_price - current;
    if (adverse > pr->max_adverse_excursion)
        pr->max_adverse_excursion = adverse;
}

double paper_risk_get_mae(const paper_risk_t *pr) {
    return pr->max_adverse_excursion;
}

double cios_paper_beta_adjusted(double exposure, double beta) {
	if (beta < 0.0) beta = 0.0;
	return exposure * beta;
}

bool paper_risk_max_dd(double peak, double equity, double limit) {
    if (peak <= 0.0) return true;
    double dd = (peak - equity) / peak;
    return dd <= limit;
}

static const double MAX_DD = 0.2;

bool paper_max_dd_breaker(double dd) {
    if (dd > MAX_DD) return true;
    return false;
}
#include <stdint.h>

double paper_vol_target(double realized_vol, double target_vol, double equity) {
    if (realized_vol <= 0.0) return 0.0;
    double scale = target_vol / realized_vol;
    if (scale > 2.0) scale = 2.0;
    return equity * scale;
}
#include <stdint.h>
// paper risk: max drawdown cap simulator (freestanding C11)
double paper_max_dd_cap(double equity, double peak, double cap) {
    double dd = (peak - equity) / peak;
    if (dd > cap) return peak * (1.0 - cap);
    return equity;
}

int paper_check_drawdown(int64_t peak, int64_t current, int64_t limit) {
    if (peak <= 0) return 0;
    int64_t dd = ((peak - current) * 10000) / peak;
    return dd > limit ? 1 : 0;
}
#include <stdint.h>

uint32_t kelly_approx(uint32_t p_win, uint32_t b_odds) {
    if (b_odds == 0) return 0;
    uint32_t q = 1000 - p_win;
    return (p_win > (q / b_odds)) ? (p_win - (q / b_odds)) : 0;
}
#include <stddef.h>

/* paper-only Kelly variant */
double paper_kelly_size(double p, double b) {
    double q = 1.0 - p;
    if (b <= 0.0) return 0.0;
    double f = (b * p - q) / b;
    return f > 0.0 ? f : 0.0;
}

double paper_max_adverse_excursion(const double *equity, size_t n) {
    if (!equity || n < 2) return 0.0;
    double peak = equity[0], mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        else if (peak - equity[i] > mae) mae = peak - equity[i];
    }
    return mae;
}
