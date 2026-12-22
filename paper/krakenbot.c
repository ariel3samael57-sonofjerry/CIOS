#include <stdint.h>
static inline bool stoch_cross_up(double k, double d, double prev_k, double prev_d) {
    return (prev_k <= prev_d) && (k > d);
}
static inline bool stoch_cross_down(double k, double d, double prev_k, double prev_d) {
    return (prev_k >= prev_d) && (k < d);
}


int64_t obv_deriv(int64_t prev, int64_t vol, int up) {
    return prev + (up ? vol : -vol);
}

static uint32_t commission_bps = 0; /* configurable, basis points */

uint64_t krakenbot_apply_commission(uint64_t notional)
{
	if (commission_bps == 0)
		return 0;
	return (notional * commission_bps) / 10000;
}

void krakenbot_set_commission(uint32_t bps)
{
	commission_bps = bps;
}
#include <math.h>
double vwap_dev_filter(double p, double v, double t) {
  if (v == 0.0) return p;
  double d = fabs(p - v) / v;
  return (d > t) ? 0.0 : p;
}
int ichimoku_signal(double* high, double* low, double* close, int n) {
  if (n < 52) return 0;
  double tenkan = (high[n-9] + low[n-9]) / 2;
  double kijun = (high[n-26] + low[n-26]) / 2;
  double span_a = (tenkan + kijun) / 2;
  double span_b = (high[n-52] + low[n-52]) / 2;
  if (close[n-1] > span_a && close[n-1] > span_b) return 1;
  if (close[n-1] < span_a && close[n-1] < span_b) return -1;
  return 0;
}
#include <stdint.h>
#include <stdint.h>

static double stoch_rsi(double rsi, double lo, double hi) {
    if (hi <= lo) return 0.0;
    double v = (rsi - lo) / (hi - lo);
    if (v < 0.0) v = 0.0;
    if (v > 1.0) v = 1.0;
    return v;
}

static double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

double paper_support_level(double high, double low, uint8_t level) {
    if (level > 6) level = 6;
    double diff = high - low;
    return high - diff * fib_levels[level];
}

static uint64_t session_vol = 0;

int krakenbot_paper_filter(uint64_t vol) {
    if (session_vol + vol > 1000000ULL) return 0;
    session_vol += vol;
    return 1;
}
#include <stdbool.h>

bool pivot_reversal(double prev_high, double prev_low, double high, double low, double close) {
    if (close > prev_high && low < prev_low)
        return true;
    if (close < prev_low && high > prev_high)
        return true;
    return false;
}
NOTES: Model emitted creation patch (--- /dev/null) despite file already existing (prompt lied about target state), so apply hit "already exists" + 3-way conflict; regenerate with correct a/ path and context from disk.
#include <stdint.h>

static int keltner_breakout(double *closes, double *highs, double *lows, size_t n, double mult) {
    if (n < 20) return 0;
    double ema = closes[0];
    double atr = highs[0] - lows[0];
    for (size_t i = 1; i < n; ++i) {
        ema = ema * 0.9 + closes[i] * 0.1;
        double tr = highs[i] - lows[i];
        atr = atr * 0.9 + tr * 0.1;
        double upper = ema + atr * mult;
        double lower = ema - atr * mult;
        if (closes[i] > upper) return 1;
        if (closes[i] < lower) return -1;
    }
    return 0;
}
#include <stdint.h>
int session_vol_filter(uint64_t sid, double vol) {
  if (sid == 0) return 0;
  return vol < 0.02;
}
#include <stddef.h>

int donchian_breakout(const double *high, const double *low, double price, size_t n, size_t period) {
    if (n < period) return 0;
    double upper = high[0];
    double lower = low[0];
    for (size_t i = 1; i < period; ++i) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}
#include <stdint.h>

static int donchian_breakout(const int32_t *high, const int32_t *low, int n, int32_t price) {
    int32_t upper = high[0];
    int32_t lower = low[0];
    for (int i = 1; i < n; i++) {
        if (high[i] > upper) upper = high[i];
        if (low[i] < lower) lower = low[i];
    }
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}

int krakenbot_signal(const int32_t *high, const int32_t *low, int n, int32_t price) {
    return donchian_breakout(high, low, n, price);
}
#include <stddef.h>

static double mean(const double *d, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += d[i];
    return n ? s / n : 0.0;
}

double krakenbot_fitness_weight(const double *durations, size_t n, double trade_dur) {
    if (!n) return 1.0;
    double m = mean(durations, n);
    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double dev = durations[i] - m;
        var += dev * dev;
    }
    double sd = n > 1 ? var / (n - 1) : 1.0;
    if (sd < 1e-9) sd = 1.0;
    double z = (trade_dur - m) / sd;
    return 1.0 / (1.0 + z * z);
}
#include <stdio.h>
/* paper-only krakenbot with stochastic oscillator */
static double stoch_osc(double high, double low, double close, double prev_high, double prev_low) {
    double k = ((close - low) / (high - low)) * 100.0;
    (void)prev_high; (void)prev_low;
    return k;
}
int main(void) {
    double k = stoch_osc(105.0, 95.0, 100.0, 0.0, 0.0);
    printf("paper stoch: %.2f\n", k);
    return 0;
}
#include <stdbool.h>

bool adx_trend_gate(double adx) {
	return adx > 25.0;
}

bool candidate_filter(double adx) {
	return adx_trend_gate(adx);
}
#include <stdint.h>
#include <stdint.h>
bool multi_tf_ema_align(double ema1, double ema5, double ema15) {
    if (ema1 > ema5 && ema5 > ema15) return true;
    if (ema1 < ema5 && ema5 < ema15) return true;
    return false;
}


double pivot_point(double h, double l, double c) {
    return (h + l + c) / 3.0;
}

int signal(double *levels, double h, double l, double c) {
    levels[0] = pivot_point(h, l, c);
    return 0;
}

static double fib_levels[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};

void fib_retrace(double high, double low, double *out_levels, int n) {
    if (n != 7) return;
    double diff = high - low;
    for (int i = 0; i < 7; i++) {
        out_levels[i] = high - diff * fib_levels[i];
    }
}
#include <stddef.h>
double donchian_breakout(const double *high, const double *low, size_t len, size_t period, double price) {
bool krakenbot_candidate_filter(float profit_factor, float threshold) {
    if (profit_factor < threshold) return false;
    return true;
}

  if (len < period || period == 0) return 0.0;
  double upper = high[len-period], lower = low[len-period];
  for (size_t i = len-period+1; i < len; ++i) {
    if (high[i] > upper) upper = high[i];
    if (low[i] < lower) lower = low[i];
  }
  if (price > upper) return 1.0;
  if (price < lower) return -1.0;
  return 0.0;
}
#include <stdbool.h>

bool macd_hist_divergence(double price[], double hist[], int n) {
    if (n < 3) return false;
    bool price_up = price[n-1] > price[n-2];
    bool hist_down = hist[n-1] < hist[n-2];
    return price_up && hist_down;
}
#include <stdint.h>

static double vwap_dev_filter(double vwap, double price, double vol, double thresh) {
    return adx >= thresh;
}

int paper_krakenbot_adx(int adx, int thresh) {
    if (adx < 0) adx = 0;
    if (thresh < 1) thresh = 25;
    if (vol <= 0.0) return 0.0;
    double dev = (price - vwap) / vwap;
    if (dev < -thresh || dev > thresh) return 0.0;
    return price;
}
#include <stdbool.h>
bool paper_krakenbot_entry(double adx, double threshold, bool paper_mode) {
    if (!paper_mode) return false;
    return adx > threshold;
}
double psar_trail(double high, double low, double close, double *sar, double *ep, double *af) {
	if (close > *sar) {
static double vwap(const double *p, const double *v, int n) {
    double pv = 0.0, tv = 0.0;
    for (int i = 0; i < n; i++) {
        pv += p[i] * v[i];
        tv += v[i];
    }
    return tv > 0.0 ? pv / tv : 0.0;
}

bool ema_alignment_filter(double ema1, double ema5, double ema15) {
    bool bull = ema1 > ema5 && ema5 > ema15;
    bool bear = ema1 < ema5 && ema5 < ema15;
    return bull || bear;
}

		*sar += *af * (*ep - *sar);
		if (low < *sar) *sar = low;
		if (close > *ep) *ep = close;
		if (*af < 0.2) *af += 0.02;
	} else {
		*sar += *af * (*ep - *sar);
		if (high > *sar) *sar = high;
		if (close < *ep) *ep = close;
		if (*af < 0.2) *af += 0.02;
	}
	return *sar;
}
#include <stdint.h>

static inline int stoch_crossover(uint16_t k, uint16_t d, uint16_t prev_k, uint16_t prev_d) {
    if (prev_k <= prev_d && k > d) return 1;
    if (prev_k >= prev_d && k < d) return -1;
    return 0;
}

int krakenbot_paper_signal(uint16_t k, uint16_t d, uint16_t prev_k, uint16_t prev_d) {
    return stoch_crossover(k, d, prev_k, prev_d);
}

static double cmf(const double *high, const double *low, const double *close,
                  const double *volume, int len, int period) {
    double sum_mf = 0.0, sum_vol = 0.0;
    for (int i = len - period; i < len; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i] + 1e-12);
        sum_mf += mfm * volume[i];
        sum_vol += volume[i];
    }
    return sum_vol > 0.0 ? sum_mf / sum_vol : 0.0;
}
#include <stddef.h>
#include <math.h>
int32_t chaikin_money_flow(const int32_t *high, const int32_t *low, const int32_t *close, const int32_t *volume, int32_t period) {
    (void)high; (void)low; (void)close; (void)volume; (void)period;
    return 0;
}


static double psar_trail(double high, double low, double sar, double af, int is_long) {
    double next = sar + af * ((is_long ? high : low) - sar);
    if (is_long && next > low) next = low;
    if (!is_long && next < high) next = high;
    return next;
}

static int64_t mae_peak;
static int64_t mae_low;

void krakenbot_report_mae(int64_t equity) {
    if (equity > mae_peak) mae_peak = equity;
    int64_t exc = mae_peak - equity;
    if (exc > mae_low) mae_low = exc;
}

int64_t krakenbot_get_mae(void) {
    return mae_low;
}

int donchian_breakout(const double *hi, const double *lo, size_t n, size_t p,
                      double *upper, double *lower, int *sig) {
    if (!hi || !lo || !upper || !lower || !sig || n < p || p == 0) return -1;
    double maxh = hi[0], minl = lo[0];
    for (size_t i = 1; i < p; ++i) {
        if (hi[i] > maxh) maxh = hi[i];
        if (lo[i] < minl) minl = lo[i];
    }
    *upper = maxh; *lower = minl;
    *sig = (hi[n-1] > maxh) ? 1 : (lo[n-1] < minl) ? -1 : 0;
    return 0;
}
double pos_size_vol_target(double equity, double vol, double tgt_vol) {
    if (vol <= 0.0) return 0.0;
    return equity * (tgt_vol / vol);
}
#include <stdint.h>

static uint64_t session_volume(uint64_t sid, uint64_t ticks) {
    (void)sid;
    return ticks * 100;
}
/* paper-only parabolic SAR trailing stop simulator */
double psar_trail(double high, double low, double close, double af) {
    static double sar = 0, ep = 0;
    if (sar == 0) { sar = low; ep = high; }
    double next = sar + af * (ep - sar);
    if (close > ep) ep = close;
    if (next > low) next = low;
    sar = next;
    return sar;
}
#include <stdint.h>

static double regime_gate_min = 25.0;
static double regime_gate_max = 45.0;

int regime_gate_sweep(double adx, double ema) {
    if (adx < regime_gate_min || adx > regime_gate_max) return 0;
    (void)ema;
    return 1;
}

int krakenbot_decide(double vol, int session) {
    if (session && vol > 0.02) return 0;
    return regime_gate(vol);
}

static double session_volatility_filter(const double *prices, size_t n, double thresh) {
    if (n < 2) return 0.0;
    double sum = 0.0, sq = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += prices[i];
        sq += prices[i] * prices[i];
    }
    double mean = sum / n;
    double var = (sq / n) - (mean * mean);
    return (var > thresh) ? 0.0 : 1.0;
}
#include <stdint.h>

static double ema(double* p, int n, int len) {
    double k = 2.0 / (n + 1), e = p[0];
    for (int i = 1; i < len; i++) e = p[i] * k + e * (1 - k);
    return e;
}

double macd(double* closes, int len) {
    if (len < 26) return 0.0;
    return ema(closes, 12, len) - ema(closes, 26, len);
}
static double ema_step(double price, double prev, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

double mtf_ema_filter(double p1, double p5, double p15,
                      double *e1, double *e5, double *e15) {
    *e1 = ema_step(p1, *e1, 0.1);
    *e5 = ema_step(p5, *e5, 0.05);
    *e15 = ema_step(p15, *e15, 0.02);
    return (*e1 > *e5 && *e5 > *e15) ? 1.0 : 0.0;
}
#include <stdint.h>

int64_t obv_filter(int64_t vol, int64_t close, int64_t prev_close, int64_t prev_obv) {
    if (close > prev_close) return prev_obv + vol;
    if (close < prev_close) return prev_obv - vol;
    return prev_obv;
}
#include <stdint.h>

static double stoch_osc(double close, double low_n, double high_n) {
    if (high_n == low_n) return 50.0;
    double k = 100.0 * (close - low_n) / (high_n - low_n);
    if (k < 0.0) k = 0.0;
    if (k > 100.0) k = 100.0;
    return k;
}

static double ema(double prev, double price, double alpha) {
    return prev * (1 - alpha) + price * alpha;
}

double keltner_upper(double ema_mid, double atr, double mult) {
    return ema_mid + atr * mult;
}

double keltner_lower(double ema_mid, double atr, double mult) {
    return ema_mid - atr * mult;
}

double paper_krakenbot_indicator(double close, double low, double high) {
    return stoch_osc(close, low, high);
}
