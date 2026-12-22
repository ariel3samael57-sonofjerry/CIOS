int keltner_breakout(double price, double ema, double atr, double mult) {
    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (price > upper) return 1;
    if (price < lower) return -1;
    return 0;
}
#include <stddef.h>
static double psar_trail(double high, double low, double sar, double af, double max_af) {
    double next = sar + af * ((high + low) / 2 - sar);
    if (af < max_af) af += 0.02;
    if (next > high) next = high;
    return next;
}


int donchian_breakout(const int32_t *high, const int32_t *low, int n, int period) {
    if (n < period) return 0;
    int32_t hh = high[n-period];
    int32_t ll = low[n-period];
    for (int i = n-period+1; i < n; i++) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    if (high[n-1] > hh) return 1;
    if (low[n-1] < ll) return -1;
    return 0;
}

void krakenbot_backtest_csv(const char *rows[], size_t n) {
    for (size_t i = 0; i < n; i++) {
        const char *p = rows[i];
        while (*p) {
            /* emit byte; host provides putchar */
            (void)*p++;
        }
        /* newline */
    }
}
#include <stdint.h>

static double corr_decay(const double *p1, const double *p2, int n, int w) {
    double s = 0.0;
    for (int i = 0; i < n - w; i += w / 2) {
        double m1 = 0, m2 = 0, v1 = 0, v2 = 0, c = 0;
        for (int j = 0; j < w; j++) { m1 += p1[i+j]; m2 += p2[i+j]; }
        m1 /= w; m2 /= w;
        for (int j = 0; j < w; j++) {
            double d1 = p1[i+j]-m1, d2 = p2[i+j]-m2;
            v1 += d1*d1; v2 += d2*d2; c += d1*d2;
        }
        s += c / ((v1*v2 > 0) ? __builtin_sqrt(v1*v2) : 1);
    }
    return s / ((n-w)/(w/2));
}

static uint64_t var95(uint64_t returns[], size_t n) {
    if (n == 0) return 0;
    size_t idx = (n * 5) / 100;
    return returns[idx];
}

uint64_t kraken_tail_size(uint64_t capital, uint64_t returns[], size_t n) {
    uint64_t v = var95(returns, n);
    if (v == 0) return capital / 20;
    uint64_t risk = capital / 100;
    if (v > risk) return capital / 50;
    return capital / 10;
}
/* paper-only; no mainnet, no keys, no live */
int obv_trend_proxy(long vol, int price_delta) {
/* paper-only Kelly sizing simulator; simulated returns, no live */
double kelly_paper(double p, double b, double q) {
    if (p < 0.0 || p > 1.0 || b <= 0.0 || q < 0.0) return 0.0;
    double f = (b * p - q) / b;
    if (f < 0.0) return 0.0;
    if (f > 1.0) return 1.0;
    return f;
}

    static long obv = 0;
    if (price_delta > 0) obv += vol;
    else if (price_delta < 0) obv -= vol;
    if (obv > 0) return 1;
    if (obv < 0) return -1;
    return 0;
}
int krakenbot_ema_align(int tf1, int tf2, int tf3) {
    if (tf1 > 0 && tf2 > 0 && tf3 > 0) return 1;
int32_t pivot_reversal_signal(int32_t high, int32_t low, int32_t close) {
    static int32_t prev_high = 0;
    static int32_t prev_low = 0;
    int32_t sig = 0;
    if (prev_high && high < prev_high && close < low) sig = -1;
    if (prev_low && low > prev_low && close > high) sig = 1;
    prev_high = high;
    prev_low = low;
    return sig;
}

    if (tf1 < 0 && tf2 < 0 && tf3 < 0) return -1;
    return 0;
}

#include <stddef.h>
static double pair_zscore(double p0, double p1, double mean, double std) {
/* paper krakenbot: volume weighted signal (testnet only) */
static int32_t vwap_signal(uint64_t vol, uint64_t px, uint64_t sum_vol)
{
    if (sum_vol == 0) return 0;
    return (int32_t)((vol * px) / sum_vol);
}

int krakenbot_paper_run(uint64_t *vols, uint64_t *pxs, int n)
{
    uint64_t sum = 0;
    for (int i = 0; i < n; i++) sum += vols[i];
    for (int i = 0; i < n; i++) {
        (void)vwap_signal(vols[i], pxs[i], sum);
    }
    return 0;
}

int regime_macd_crossover(const double *close, size_t n) {
    if (n < 26) return 0;
    double ema12 = close[n-1], ema26 = close[n-1];
    for (size_t i = n-2; i < n; --i) {
        ema12 = ema12 * 0.85 + close[i] * 0.15;
        ema26 = ema26 * 0.92 + close[i] * 0.08;
    }
    double macd = ema12 - ema26;
    return (macd > 0.0) ? 1 : -1;
}

    if (std == 0.0) return 0.0;
    return (p0 - mean * p1) / std;
}
int krakenbot_backtest(const double *prices0, const double *prices1, size_t n,
                       double entry, double exit, double *pnl) {
    if (!prices0 || !prices1 || n < 2 || !pnl) return -1;
    double pos = 0.0, entry_z = 0.0, acc = 0.0;
    for (size_t i = 1; i < n; ++i) {
        double z = pair_zscore(prices0[i], prices1[i], 1.0, 0.02);
        if (pos == 0.0 && z < -entry) { pos = 1.0; entry_z = z; }
        else if (pos == 1.0 && z > -exit) { acc += (z - entry_z); pos = 0.0; }
    }
    *pnl = acc;
    return 0;
}
#include <math.h>
double mean_reversion_backtest(const double *prices, size_t n, double threshold) {
    double pos = 0.0, pnl = 0.0;
    for (size_t i = 1; i < n; i++) {
        double dev = prices[i] - prices[i-1];
        if (dev < -threshold && pos <= 0.0) pos = 1.0;
        else if (dev > threshold && pos >= 0.0) pos = -1.0;
        pnl += pos * dev;
    }
    return pnl;
}

bool is_high_vol_session(int hour_utc) {
    if (hour_utc < 0 || hour_utc > 23) return false;
    return (hour_utc >= 13 && hour_utc <= 17) ||
           (hour_utc >= 8 && hour_utc <= 10);
}

static double rv_sum_sq(double *r, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) s += r[i] * r[i];
    return s;
}

double realized_volatility(double *returns, int n) {
    if (n <= 0) return 0.0;
    double sum = rv_sum_sq(returns, n);
    return sqrt(sum / n);
}
#include <stdint.h>

static double ema(double price, double prev, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

int backtest_dual_ema(const double *prices, int n, double alpha_fast, double alpha_slow) {
    if (n < 2) return 0;
    double ef = prices[0];
    double es = prices[0];
    int pos = 0;
    for (int i = 1; i < n; i++) {
        ef = ema(prices[i], ef, alpha_fast);
        es = ema(prices[i], es, alpha_slow);
        if (ef > es && pos <= 0) pos = 1;
        else if (ef < es && pos >= 0) pos = -1;
    }
    return pos;
}
#include <stdint.h>
    if (mdd <= 0.0) return 0.0;
    double calmar = ret / mdd;
    return ret + calmar_w * calmar;
}
double kraken_fitness(double ret, double mdd, double calmar_w) {

static int adx_filter(uint16_t plus_di, uint16_t minus_di, uint16_t adx) {
    if (adx < 25) return 0;
    if (plus_di > minus_di) return 1;
    if (minus_di > plus_di) return -1;
    return 0;
}

int krakenbot_trend(uint16_t plus_di, uint16_t minus_di, uint16_t adx) {
    return adx_filter(plus_di, minus_di, adx);
}
#include <stdint.h>

typedef struct {
    uint64_t max_dd_duration;
    uint64_t current_dd_start;
} drawdown_tracker;

void update_drawdown(drawdown_tracker *t, int is_drawdown, uint64_t time) {
    if (is_drawdown) {
        if (t->current_dd_start == 0) {
            t->current_dd_start = time;
        }
    } else if (t->current_dd_start != 0) {
        uint64_t dur = time - t->current_dd_start;
        if (dur > t->max_dd_duration) {
            t->max_dd_duration = dur;
        }
        t->current_dd_start = 0;
    }
}
#include <stdint.h>
static double donchian_high(const double *p, int n, int len) {
  double m = p[n];
  for (int i = 1; i < len; i++) if (p[n-i] > m) m = p[n-i];
  return m;
}
static double donchian_low(const double *p, int n, int len) {
  double m = p[n];
  for (int i = 1; i < len; i++) if (p[n-i] < m) m = p[n-i];
  return m;
}
int kraken_breakout(const double *price, int idx, int period) {
  if (idx < period) return 0;
  return (price[idx] > donchian_high(price, idx-1, period)) ? 1 :
         (price[idx] < donchian_low(price, idx-1, period)) ? -1 : 0;
}
#include <stdint.h>
/* paper-only krakenbot: session-volume filter */
bool filter_session(int hour_utc) {
    if (hour_utc >= 0 && hour_utc < 8) return true; /* Asian */
    if (hour_utc >= 7 && hour_utc < 16) return true; /* European */
    if (hour_utc >= 13 && hour_utc < 22) return true; /* US */
    return false;
}

int krakenbot_session_volume_filter(uint64_t vol) {
    if (vol == 0) return 0;
    return 1;
}
NOTES: Model emitted --- /dev/null creation patch despite prompt claiming non-existence, but krakenbot.c already existed causing apply conflict and hunk skip; regenerated diff targets existing file to match reality and apply cleanly.
#include <stddef.h>

static double sma(const double *p, int n, int w, int i) {
    if (i < w - 1) return 0.0;
    double s = 0.0;
    for (int j = i - w + 1; j <= i; j++) s += p[j];
    return s / w;
}

int krakenbot_backtest(const double *prices, int n, int short_w, int long_w) {
    if (!prices || n <= long_w || short_w >= long_w) return 0;
    int pos = 0, trades = 0;
    double prev_short = 0.0, prev_long = 0.0;
    for (int i = long_w - 1; i < n; i++) {
        double s = sma(prices, n, short_w, i);
        double l = sma(prices, n, long_w, i);
        if (prev_short > 0.0 && prev_long > 0.0) {
            if (prev_short <= prev_long && s > l) { if (!pos) { pos = 1; trades++; } }
            else if (prev_short >= prev_long && s < l) { if (pos) { pos = 0; trades++; } }
        }
        prev_short = s; prev_long = l;
    }
    return trades;
}
#include <stdint.h>
static double slippage_from_depth(double depth, double size) {
    if (size <= 0.0 || depth <= 0.0) return 0.0;
    if (size <= depth) return 0.0;
    double excess = size - depth;
    return (excess / depth) * 0.005;
}
#include <stdint.h>
static int32_t stoch_k, stoch_d;
int krakenbot_filter(int32_t close, int32_t high, int32_t low) {
    int32_t hh = high, ll = low;
    stoch_k = ((close - ll) * 100) / (hh - ll + 1);
    stoch_d = (stoch_d * 2 + stoch_k) / 3;
    if (stoch_k > stoch_d && stoch_k > 20) return 1;
    if (stoch_k < stoch_d && stoch_k < 80) return -1;
    return 0;
}
#include <stdint.h>
static int32_t donchian_high(const int32_t *h, int n, int p) {
    int32_t m = h[n-p]; for (int i=1; i<p; i++) if (h[n-i]>m) m=h[n-i]; return m;
}
static int32_t donchian_low(const int32_t *l, int n, int p) {
    int32_t m = l[n-p]; for (int i=1; i<p; i++) if (l[n-i]<m) m=l[n-i]; return m;
}
int paper_krakenbot(const int32_t *hi, const int32_t *lo, int len, int period) {
    if (len < period) return 0; return donchian_high(hi,len-1,period) - donchian_low(lo,len-1,period);
}
#include <stdint.h>

double keltner_breakout(double price, double ema, double atr, double mult) {
    double upper = ema + atr * mult;
    double lower = ema - atr * mult;
    if (price > upper) return 1.0;
    if (price < lower) return -1.0;
    return 0.0;
}
#include <stddef.h>

void fib_retrace(double high, double low, double *levels, size_t n) {
    double diff = high - low;
    double fib[7] = {0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0};
    for (size_t i = 0; i < n && i < 7; ++i) {
        levels[i] = high - diff * fib[i];
    }
}
#include <stdint.h>

static uint32_t rng = 0x12345678;

static uint32_t mc_next(void) {
    rng = rng * 1103515245U + 12345U;
    return rng;
}

uint32_t kraken_slippage_mc(uint32_t mid, uint32_t vol, uint32_t iters) {
    uint64_t sum = 0;
    for (uint32_t i = 0; i < iters; i++) {
        uint32_t r = mc_next() % (vol + 1);
        sum += (mid * (10000U + r)) / 10000U;
    }
    return (uint32_t)(sum / iters);
}
double fitness_max_dd_recovery(double peak, double trough, double recovered) {
    if (peak <= 0.0) return 0.0;
static double bootstrap_ci(const double *samples, uint32_t n, uint32_t B) {
    double sum = 0.0, sumsq = 0.0;
    for (uint32_t b = 0; b < B; b++) {
        double bs = 0.0;
        for (uint32_t i = 0; i < n; i++) {
            uint32_t idx = (uint32_t)((b * 6364136223846793005ULL + i) % n);
            bs += samples[idx];
        }
        bs /= n;
        sum += bs;
        sumsq += bs * bs;
    }
    double mean = sum / B;
    double var = (sumsq / B) - (mean * mean);
    return (var > 0.0) ? var : 0.0;
}

    double dd = (peak - trough) / peak;
    if (dd <= 0.0) return 1.0;
    double rec = recovered / (peak - trough);
    return rec / (1.0 + dd);
}
#include <stdint.h>

void fib_retrace(double high, double low, double *levels) {
    double d = high - low;
    levels[0] = high - 0.236 * d;
    levels[1] = high - 0.382 * d;
    levels[2] = high - 0.500 * d;
    levels[3] = high - 0.618 * d;
    levels[4] = high - 0.786 * d;
}
#include <stdint.h>

static uint64_t permute(uint64_t *returns, size_t n, uint32_t seed) {
    uint64_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        size_t j = (seed + i) % n;
        sum += returns[j];
    }
    return sum;
}

int kraken_monte_carlo(const uint64_t *strat_returns, size_t n, uint32_t iters) {
    uint64_t base = 0;
    for (size_t i = 0; i < n; i++) base += strat_returns[i];
    uint32_t robust = 0;
    for (uint32_t k = 0; k < iters; k++) {
        if (permute((uint64_t*)strat_returns, n, k) < base) robust++;
    }
    return (robust * 100) / iters;
}
#include <stdint.h>

static double kraken_fitness(double profit, uint32_t trades, uint32_t window) {
    if (window == 0) return profit;
    double freq = (double)trades / (double)window;
    double penalty = freq > 1.0 ? 1.0 : freq;
    return profit * (1.0 - 0.25 * penalty);
}
#include <stdint.h>
double kraken_pivot_s1(double h, double l, double c) {
    double p = (h + l + c) / 3.0;
    return 2.0 * p - h;
}
double kraken_pivot_r1(double h, double l, double c) {
    double p = (h + l + c) / 3.0;
    return 2.0 * p - l;
}

static int ema_cross_regime_backtest(const double *closes, size_t n,
                                     int tf_fast, int tf_slow, int regime_len) {
    if (n < (size_t)(tf_slow + regime_len)) return 0;
    double ef = 2.0 / (tf_fast + 1), es = 2.0 / (tf_slow + 1);
    double ema_f = closes[0], ema_s = closes[0];
    int regime = 0;
    for (size_t i = 1; i < n; ++i) {
        ema_f = closes[i] * ef + ema_f * (1 - ef);
        ema_s = closes[i] * es + ema_s * (1 - es);
        if (i >= (size_t)regime_len) regime = (closes[i] > closes[i - regime_len]);
        if (ema_f > ema_s && regime) return 1;
    }
    return 0;
}
#include <stdio.h>
int ichimoku_cloud_filter(void) {
    /* stub */
    return 0;
}

#include <time.h>

static double total_pv;
static double total_vol;

double vwap_update(double price, double vol) {
    if (vol <= 0) return total_pv / (total_vol > 0 ? total_vol : 1);
    total_pv += price * vol;
    total_vol += vol;
    return total_pv / total_vol;
}

#define SESSION_START 1672531200 // 2023-01-01 00:00:00 UTC
#define SESSION_END 1672617600   // 2023-01-02 00:00:00 UTC

int is_session_open() {
    time_t now = time(NULL);
    return now >= SESSION_START && now < SESSION_END;
}

void krakenbot_process_order() {
    if (!is_session_open()) {
        printf("Session is closed. No order processed.\n");
        return;
    }
    // Process order logic here
    printf("Order processed.\n");
}

int main() {
    krakenbot_process_order();
    return 0;
}

int krakenbot_step(float k, float d) {
    return krakenbot_rsi_cross(k, d);
}


This patch adds a session-based time filter to the paper krakenbot engine. The `is_session_open` function checks if the current time is within the specified session period. If the session is closed, the `krakenbot_process_order` function will not process any orders and will print a message indicating that the session is closed.
