#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double price;
    double rsi;
} Candle;

static double compute_rsi(const double *closes, int n, int period) {
    if (n <= period) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (int i = 1; i <= period; i++) {
        double diff = closes[i] - closes[i-1];
        if (diff > 0) gain += diff;
        else loss -= diff;
    }
    double avg_gain = gain / period;
    double avg_loss = loss / period;
    if (avg_loss == 0) return 100.0;
    double rs = avg_gain / avg_loss;
    return 100.0 - (100.0 / (1.0 + rs));
}

static int detect_divergence(const Candle *candles, int n, int lookback) {
    if (n < lookback + 1) return 0;
    int last_idx = n - 1;
    int prev_idx = last_idx - lookback;
    
    // Bullish divergence: price makes lower low, RSI makes higher low
    if (candles[last_idx].price < candles[prev_idx].price && 
        candles[last_idx].rsi > candles[prev_idx].rsi) {
        return 1;
    }
    
    // Bearish divergence: price makes higher high, RSI makes lower high
    if (candles[last_idx].price > candles[prev_idx].price && 
        candles[last_idx].rsi < candles[prev_idx].rsi) {
        return -1;
    }
    
    return 0;
}

static void generate_synthetic_data(Candle *candles, int n) {
    // Synthetic BTC/USDT 2026-Q1 data (deterministic)
    double base_price = 45000.0;
    for (int i = 0; i < n; i++) {
        // Simple sine wave + noise for synthetic data
        double wave = 1000.0 * sin((double)i * 0.1);
        double noise = ((i * 7919) % 100) - 50.0;
        candles[i].price = base_price + wave + noise;
        
        // Compute RSI using previous 14 periods
        if (i >= 14) {
            double closes[15];
            for (int j = 0; j < 15; j++) {
                closes[j] = candles[i - 14 + j].price;
            }
            candles[i].rsi = compute_rsi(closes, 15, 14);
        } else {
            candles[i].rsi = 50.0;
        }
    }
}

int main(void) {
    const int n_candles = 90; // 90 days in Q1
    const int lookback = 5;
    
    Candle *candles = (Candle *)malloc(n_candles * sizeof(Candle));
    if (!candles) {
        fprintf(stderr, "Memory allocation failed\n");
        return 1;
    }
    
    generate_synthetic_data(candles, n_candles);
    
    int signals = 0;
    int bullish = 0;
    int bearish = 0;
    
    for (int i = lookback; i < n_candles; i++) {
        int sig = detect_divergence(candles, i + 1, lookback);
        if (sig != 0) {
            signals++;
            if (sig > 0) bullish++;
            else bearish++;
        }
    }
    
    printf("Paper Backtest: RSI Divergence on BTC/USDT 2026-Q1\n");
    printf("Synthetic data only. No mainnet, no real wallets.\n");
    printf("Total candles: %d\n", n_candles);
    printf("Lookback period: %d\n", lookback);
    printf("Total divergence signals: %d\n", signals);
    printf("Bullish divergences: %d\n", bullish);
    printf("Bearish divergences: %d\n", bearish);
    
    free(candles);
    return 0;
}
