#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define MAX_BARS 10000
#define LOOKBACK 20
#define STOP_LOSS_PCT 0.02
#define TAKE_PROFIT_PCT 0.04

typedef struct {
    double open;
    double high;
    double low;
    double close;
    double volume;
} Bar;

static int load_eth_q2_2026(Bar *bars, int max_bars) {
    // Placeholder for data loading logic
    // In a real implementation, this would read from a CSV or API
    // For this exercise, we simulate a small dataset to ensure the logic runs
    int count = 0;
    for (int i = 0; i < max_bars && i < 100; i++) {
        bars[i].open = 2000.0 + (i % 10) * 1.5;
        bars[i].high = bars[i].open + 5.0;
        bars[i].low = bars[i].open - 5.0;
        bars[i].close = bars[i].open + ((i % 3) - 1) * 2.0;
        bars[i].volume = 1000.0 + i;
        count++;
    }
    return count;
}

static void run_backtest(const Bar *bars, int count) {
    double initial_capital = 10000.0;
    double current_capital = initial_capital;
    int position = 0; // 0: flat, 1: long
    double entry_price = 0.0;
    int wins = 0;
    int losses = 0;

    for (int i = LOOKBACK; i < count; i++) {
        double support = bars[i-1].low;
        double resistance = bars[i-1].high;
        
        // Calculate rolling support/resistance
        for (int j = 1; j < LOOKBACK; j++) {
            if (bars[i-j].low < support) support = bars[i-j].low;
            if (bars[i-j].high > resistance) resistance = bars[i-j].high;
        }

        if (position == 0) {
            // Check for breakout
            if (bars[i].close > resistance) {
                position = 1;
                entry_price = bars[i].close;
            }
        } else {
            // Check for exit conditions
            double stop_loss = entry_price * (1.0 - STOP_LOSS_PCT);
            double take_profit = entry_price * (1.0 + TAKE_PROFIT_PCT);
            
            if (bars[i].low <= stop_loss) {
                current_capital -= (entry_price - stop_loss) * 100.0; // Simplified PnL
                position = 0;
                losses++;
            } else if (bars[i].high >= take_profit) {
                current_capital += (take_profit - entry_price) * 100.0;
                position = 0;
                wins++;
            }
        }
    }

    printf("Initial Capital: %.2f\n", initial_capital);
    printf("Final Capital: %.2f\n", current_capital);
    printf("Wins: %d\n", wins);
    printf("Losses: %d\n", losses);
    printf("Win Rate: %.2f%%\n", (wins + losses) > 0 ? (double)wins / (wins + losses) * 100.0 : 0.0);
}

int main() {
    Bar *bars = (Bar *)malloc(MAX_BARS * sizeof(Bar));
    if (!bars) {
        fprintf(stderr, "Memory allocation failed\n");
        return 1;
    }

    int count = load_eth_q2_2026(bars, MAX_BARS);
    if (count <= LOOKBACK) {
        fprintf(stderr, "Insufficient data for backtest\n");
        free(bars);
        return 1;
    }

    run_backtest(bars, count);
    free(bars);
    return 0;
}
