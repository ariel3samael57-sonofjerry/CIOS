/* Paper backtest of breakout strategy on high-volume pairs.
 * Freestanding C11, no libc. Paper/testnet only. */

#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t timestamp;
    uint64_t open;
    uint64_t high;
    uint64_t low;
    uint64_t close;
    uint64_t volume;
} candle_t;

typedef struct {
    uint64_t entry_price;
    uint64_t exit_price;
    uint64_t entry_time;
    uint64_t exit_time;
    int64_t pnl;
    int won;
} trade_t;

static const candle_t btc_usdt_1h[] = {
    {1704067200, 42000, 42500, 41800, 42300, 1500},
    {1704070800, 42300, 42800, 42200, 42600, 1800},
    {1704074400, 42600, 43200, 42500, 43000, 2200},
    {1704078000, 43000, 43500, 42800, 43300, 2000},
    {1704081600, 43300, 43800, 43100, 43600, 2500},
    {1704085200, 43600, 44200, 43400, 44000, 3000},
    {1704088800, 44000, 44500, 43800, 44300, 2800},
    {1704092400, 44300, 44800, 44100, 44600, 2600},
    {1704096000, 44600, 45200, 44400, 45000, 3200},
    {1704099600, 45000, 45500, 44800, 45300, 3100},
    {1704103200, 45300, 45800, 45100, 45600, 2900},
    {1704106800, 45600, 46200, 45400, 46000, 3500},
    {1704110400, 46000, 46500, 45800, 46300, 3300},
    {1704114000, 46300, 46800, 46100, 46600, 3000},
    {1704117600, 46600, 47200, 46400, 47000, 3800},
    {1704121200, 47000, 47500, 46800, 47300, 3600},
    {1704124800, 47300, 47800, 47100, 47600, 3400},
    {1704128400, 47600, 48200, 47400, 48000, 4000},
    {1704132000, 48000, 48500, 47800, 48300, 3800},
    {1704135600, 48300, 48800, 48100, 48600, 3500},
};

static uint64_t highest_high(const candle_t *candles, size_t start, size_t len) {
    uint64_t hh = 0;
    for (size_t i = 0; i < len; i++) {
        if (candles[start + i].high > hh) hh = candles[start + i].high;
    }
    return hh;
}

static uint64_t lowest_low(const candle_t *candles, size_t start, size_t len) {
    uint64_t ll = ~0ULL;
    for (size_t i = 0; i < len; i++) {
        if (candles[start + i].low < ll) ll = candles[start + i].low;
    }
    return ll;
}

static int run_breakout_backtest(const candle_t *candles, size_t n, int lookback, trade_t *trades, size_t max_trades) {
    size_t trade_count = 0;
    int in_position = 0;
    uint64_t entry_price = 0;
    uint64_t entry_time = 0;
    uint64_t stop_loss = 0;
    uint64_t take_profit = 0;

    for (size_t i = lookback; i < n && trade_count < max_trades; i++) {
        uint64_t hh = highest_high(candles, i - lookback, lookback);
        uint64_t ll = lowest_low(candles, i - lookback, lookback);
        uint64_t close = candles[i].close;
        uint64_t high = candles[i].high;
        uint64_t low = candles[i].low;

        if (!in_position) {
            if (high > hh) {
                in_position = 1;
                entry_price = hh;
                entry_time = candles[i].timestamp;
                stop_loss = ll;
                take_profit = entry_price + 2 * (entry_price - stop_loss);
            }
        } else {
            if (low <= stop_loss) {
                trades[trade_count++] = (trade_t){
                    .entry_price = entry_price,
                    .exit_price = stop_loss,
                    .entry_time = entry_time,
                    .exit_time = candles[i].timestamp,
                    .pnl = (int64_t)stop_loss - (int64_t)entry_price,
                    .won = 0
                };
                in_position = 0;
            } else if (high >= take_profit) {
                trades[trade_count++] = (trade_t){
                    .entry_price = entry_price,
                    .exit_price = take_profit,
                    .entry_time = entry_time,
                    .exit_time = candles[i].timestamp,
                    .pnl = (int64_t)take_profit - (int64_t)entry_price,
                    .won = 1
                };
                in_position = 0;
            }
        }
    }

    if (in_position && trade_count < max_trades) {
        trades[trade_count++] = (trade_t){
            .entry_price = entry_price,
            .exit_price = candles[n-1].close,
            .entry_time = entry_time,
            .exit_time = candles[n-1].timestamp,
            .pnl = (int64_t)candles[n-1].close - (int64_t)entry_price,
            .won = candles[n-1].close > entry_price
        };
    }

    return (int)trade_count;
}

int main(void) {
    trade_t trades[10];
    int n_trades = run_breakout_backtest(btc_usdt_1h, sizeof(btc_usdt_1h)/sizeof(candle_t), 5, trades, 10);

    int64_t total_pnl = 0;
    int wins = 0;
    for (int i = 0; i < n_trades; i++) {
        total_pnl += trades[i].pnl;
        if (trades[i].won) wins++;
    }

    return (n_trades > 0 && total_pnl > 0) ? 0 : 1;
}
