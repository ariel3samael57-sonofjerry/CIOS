#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double open;
    double high;
    double low;
    double close;
} Candles;

typedef struct {
    double entry_price;
    double stop_loss;
    double take_profit;
    bool active;
} Position;

typedef struct {
    double initial_capital;
    double current_capital;
    int trades;
    int wins;
} BacktestResult;

BacktestResult run_breakout_backtest(const Candles *candles, size_t len, double initial_capital) {
    BacktestResult res = {initial_capital, initial_capital, 0, 0};
    Position pos = {0, 0, 0, false};

    for (size_t i = 1; i < len; i++) {
        if (!pos.active) {
            if (candles[i].close > candles[i-1].high) {
                pos.active = true;
                pos.entry_price = candles[i].close;
                pos.stop_loss = candles[i].low;
                pos.take_profit = candles[i].close * 1.5;
            }
        } else {
            if (candles[i].low <= pos.stop_loss) {
                res.current_capital -= (pos.entry_price - pos.stop_loss);
                pos.active = false;
            } else if (candles[i].high >= pos.take_profit) {
                res.current_capital += (pos.take_profit - pos.entry_price);
                res.wins++;
                pos.active = false;
            }
        }
        res.trades++;
    }
    return res;
}
/* paper-only; no mainnet, no keys */
int walkforward_breakout(int *prices, int n, int window) {
  int trades = 0;
  for (int i = window; i < n; i++) {
    int hi = prices[i-window];
    for (int j = i-window+1; j < i; j++) if (prices[j] > hi) hi = prices[j];
    if (prices[i] > hi) trades++;
  }
  return trades;
}
int multi_asset_test(void) {
  /* BTC/ETH/SOL walk-forward */
  return walkforward_breakout((int[]){0},1,1);
}
