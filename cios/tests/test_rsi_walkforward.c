#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef struct {
    double close;
    double rsi;
} Bar;

static int compute_rsi(const double *closes, int n, int period, double *rsi_out) {
    if (n < period + 1) return -1;
    double avg_gain = 0.0, avg_loss = 0.0;
    for (int i = 1; i <= period; i++) {
        double change = closes[i] - closes[i-1];
        if (change > 0) avg_gain += change;
        else avg_loss -= change;
    }
    avg_gain /= period;
    avg_loss /= period;
    rsi_out[0] = 100.0 - (100.0 / (1.0 + (avg_loss == 0 ? 1e9 : avg_gain / avg_loss)));
    for (int i = period + 1; i < n; i++) {
        double change = closes[i] - closes[i-1];
        double gain = change > 0 ? change : 0.0;
        double loss = change < 0 ? -change : 0.0;
        avg_gain = (avg_gain * (period - 1) + gain) / period;
        avg_loss = (avg_loss * (period - 1) + loss) / period;
        rsi_out[i - period] = 100.0 - (100.0 / (1.0 + (avg_loss == 0 ? 1e9 : avg_gain / avg_loss)));
    }
    return 0;
}

static double walkforward_rsi(const double *closes, int n, int period, int train_len, int test_len) {
    double *rsi = malloc((n - period) * sizeof(double));
    if (!rsi) return -1.0;
    if (compute_rsi(closes, n, period, rsi) != 0) { free(rsi); return -1.0; }
    
    double total_pnl = 0.0;
    int start = 0;
    while (start + train_len + test_len <= n) {
        int train_end = start + train_len;
        int test_end = train_end + test_len;
        
        double buy_threshold = 30.0;
        double sell_threshold = 70.0;
        int position = 0;
        double entry_price = 0.0;
        
        for (int i = train_end; i < test_end; i++) {
            double r = rsi[i - period];
            if (position == 0 && r < buy_threshold) {
                position = 1;
                entry_price = closes[i];
            } else if (position == 1 && r > sell_threshold) {
                total_pnl += (closes[i] - entry_price) / entry_price;
                position = 0;
            }
        }
        if (position == 1) {
            total_pnl += (closes[test_end - 1] - entry_price) / entry_price;
        }
        start = test_end;
    }
    free(rsi);
    return total_pnl;
}

int main(void) {
    int n = 100;
    double *closes = malloc(n * sizeof(double));
    if (!closes) return 1;
    
    srand(42);
    closes[0] = 100.0;
    for (int i = 1; i < n; i++) {
        double change = (rand() / (double)RAND_MAX - 0.5) * 2.0;
        closes[i] = closes[i-1] * (1.0 + change / 100.0);
    }
    
    int period = 14;
    int train_len = 40;
    int test_len = 10;
    
    double pnl = walkforward_rsi(closes, n, period, train_len, test_len);
    
    if (pnl < -1.0 || pnl > 1.0) {
        fprintf(stderr, "FAIL: PNL out of bounds: %f\n", pnl);
        free(closes);
        return 1;
    }
    
    printf("PASS: Walk-forward RSI PNL: %f\n", pnl);
    free(closes);
    return 0;
}
