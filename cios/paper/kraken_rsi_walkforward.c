#include <stdint.h>
#include <math.h>

typedef struct {
    double price;
    double rsi;
} Bar;

typedef struct {
    double entry_price;
    double exit_price;
    int64_t entry_idx;
    int64_t exit_idx;
    double pnl;
} Trade;

static double compute_rsi(const double *prices, int64_t n, int64_t period) {
    if (n <= period) return 50.0;
    
    double avg_gain = 0.0;
    double avg_loss = 0.0;
    
    for (int64_t i = 1; i <= period; i++) {
        double change = prices[i] - prices[i-1];
        if (change > 0) avg_gain += change;
        else avg_loss += -change;
    }
    
    avg_gain /= (double)period;
    avg_loss /= (double)period;
    
    if (avg_loss == 0.0) return 100.0;
    
    double rs = avg_gain / avg_loss;
    return 100.0 - (100.0 / (1.0 + rs));
}

static void walkforward_backtest(const double *prices, int64_t n, int64_t train_size, int64_t test_size, int64_t rsi_period, double rsi_buy, double rsi_sell, Trade *trades, int64_t *num_trades) {
    *num_trades = 0;
    int64_t total_steps = train_size + test_size;
    
    for (int64_t start = 0; start + total_steps <= n; start += test_size) {
        int64_t train_end = start + train_size;
        int64_t test_end = train_end + test_size;
        
        double avg_rsi = 0.0;
        for (int64_t i = start; i < train_end; i++) {
            avg_rsi += compute_rsi(prices, i + 1, rsi_period);
        }
        avg_rsi /= (double)train_size;
        
        double buy_threshold = avg_rsi - 10.0;
        double sell_threshold = avg_rsi + 10.0;
        
        int in_position = 0;
        double entry_price = 0.0;
        int64_t entry_idx = 0;
        
        for (int64_t i = train_end; i < test_end; i++) {
            double rsi = compute_rsi(prices, i + 1, rsi_period);
            
            if (!in_position && rsi < buy_threshold) {
                in_position = 1;
                entry_price = prices[i];
                entry_idx = i;
            } else if (in_position && rsi > sell_threshold) {
                in_position = 0;
                Trade t;
                t.entry_price = entry_price;
                t.exit_price = prices[i];
                t.entry_idx = entry_idx;
                t.exit_idx = i;
                t.pnl = (t.exit_price - t.entry_price) / t.entry_price;
                trades[(*num_trades)++] = t;
            }
        }
        
        if (in_position) {
            Trade t;
            t.entry_price = entry_price;
            t.exit_price = prices[test_end - 1];
            t.entry_idx = entry_idx;
            t.exit_idx = test_end - 1;
            t.pnl = (t.exit_price - t.entry_price) / t.entry_price;
            trades[(*num_trades)++] = t;
        }
    }
}

int main(void) {
    double prices[] = {
        100.0, 101.0, 102.0, 101.5, 100.5, 99.5, 98.5, 99.0, 100.0, 101.0,
        102.0, 103.0, 102.5, 101.5, 100.5, 99.5, 98.5, 99.0, 100.0, 101.0,
        102.0, 103.0, 104.0, 103.5, 102.5, 101.5, 100.5, 99.5, 98.5, 99.0,
        100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 104.5, 103.5, 102.5, 101.5,
        100.5, 99.5, 98.5, 99.0, 100.0, 101.0, 102.0, 103.0, 104.0, 105.0
    };
    int64_t n = sizeof(prices) / sizeof(prices[0]);
    
    Trade trades[100];
    int64_t num_trades = 0;
    
    walkforward_backtest(prices, n, 20, 10, 14, 30.0, 70.0, trades, &num_trades);
    
    double total_pnl = 0.0;
    int wins = 0;
    for (int64_t i = 0; i < num_trades; i++) {
        total_pnl += trades[i].pnl;
        if (trades[i].pnl > 0) wins++;
    }
    
    double win_rate = (num_trades > 0) ? (double)wins / (double)num_trades : 0.0;
    double avg_pnl = (num_trades > 0) ? total_pnl / (double)num_trades : 0.0;
    
    if (num_trades == 0) return 1;
    if (win_rate < 0.3) return 1;
    if (avg_pnl <= 0.0) return 1;
    
    return 0;
}
