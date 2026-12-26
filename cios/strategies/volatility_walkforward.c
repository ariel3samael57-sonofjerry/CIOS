#include <stdint.h>
#include <stddef.h>

typedef struct {
    double close;
    double high;
    double low;
} PriceData;

typedef struct {
    double upper;
    double middle;
    double lower;
} ChannelState;

typedef struct {
    int period;
    double multiplier;
} BollingerConfig;

typedef struct {
    int period;
    double multiplier;
} KeltnerConfig;

typedef struct {
    int64_t entry_index;
    int direction;
    double entry_price;
    double exit_price;
    double pnl;
} Trade;

static double mean(const double *data, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += data[i];
    return sum / (double)n;
}

static double stdev(const double *data, size_t n, double mu) {
    double sum_sq = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = data[i] - mu;
        sum_sq += diff * diff;
    }
    return sum_sq / (double)n;
}

static void compute_bollinger(const PriceData *prices, size_t n, size_t idx, const BollingerConfig *cfg, ChannelState *out) {
    if (idx < (size_t)cfg->period) {
        out->upper = 0.0;
        out->middle = 0.0;
        out->lower = 0.0;
        return;
    }
    
    double window[100];
    size_t len = (size_t)cfg->period;
    for (size_t i = 0; i < len; i++) {
        window[i] = prices[idx - len + 1 + i].close;
    }
    
    double mu = mean(window, len);
    double sd = stdev(window, len, mu);
    
    out->middle = mu;
    out->upper = mu + cfg->multiplier * sd;
    out->lower = mu - cfg->multiplier * sd;
}

static void compute_keltner(const PriceData *prices, size_t n, size_t idx, const KeltnerConfig *cfg, ChannelState *out) {
    if (idx < (size_t)cfg->period) {
        out->upper = 0.0;
        out->middle = 0.0;
        out->lower = 0.0;
        return;
    }
    
    double window[100];
    size_t len = (size_t)cfg->period;
    double sum = 0.0;
    for (size_t i = 0; i < len; i++) {
        double range = prices[idx - len + 1 + i].high - prices[idx - len + 1 + i].low;
        window[i] = range;
        sum += range;
    }
    
    double atr = sum / (double)len;
    double mid = prices[idx].close;
    
    out->middle = mid;
    out->upper = mid + cfg->multiplier * atr;
    out->lower = mid - cfg->multiplier * atr;
}

int run_walkforward_test(const PriceData *prices, size_t n, const BollingerConfig *boll_cfg, const KeltnerConfig *kelt_cfg, Trade *trades, size_t max_trades, size_t *out_trade_count) {
    if (!prices || n < 10 || !boll_cfg || !kelt_cfg || !trades || max_trades == 0) return -1;
    
    *out_trade_count = 0;
    int position = 0;
    double entry_price = 0.0;
    int64_t entry_idx = -1;
    
    for (size_t i = 0; i < n; i++) {
        ChannelState boll, kelt;
        compute_bollinger(prices, n, i, boll_cfg, &boll);
        compute_keltner(prices, n, i, kelt_cfg, &kelt);
        
        if (boll.upper == 0.0 || kelt.upper == 0.0) continue;
        
        double price = prices[i].close;
        
        if (position == 0) {
            if (price < boll.lower && price < kelt.lower) {
                position = 1;
                entry_price = price;
                entry_idx = (int64_t)i;
            }
        } else if (position == 1) {
            if (price > boll.upper || price > kelt.upper) {
                if (*out_trade_count < max_trades) {
                    trades[*out_trade_count].entry_index = entry_idx;
                    trades[*out_trade_count].direction = 1;
                    trades[*out_trade_count].entry_price = entry_price;
                    trades[*out_trade_count].exit_price = price;
                    trades[*out_trade_count].pnl = price - entry_price;
                    (*out_trade_count)++;
                }
                position = 0;
            }
        }
    }
    
    return 0;
}

int test_walkforward_basic(void) {
    PriceData data[10] = {
        {100.0, 101.0, 99.0},
        {101.0, 102.0, 100.0},
        {102.0, 103.0, 101.0},
        {103.0, 104.0, 102.0},
        {104.0, 105.0, 103.0},
        {105.0, 106.0, 104.0},
        {106.0, 107.0, 105.0},
        {107.0, 108.0, 106.0},
        {108.0, 109.0, 107.0},
        {109.0, 110.0, 108.0}
    };
    
    BollingerConfig boll = {5, 2.0};
    KeltnerConfig kelt = {5, 2.0};
    Trade trades[10];
    size_t count = 0;
    
    int ret = run_walkforward_test(data, 10, &boll, &kelt, trades, 10, &count);
    if (ret != 0) return 1;
    
    return 0;
}
