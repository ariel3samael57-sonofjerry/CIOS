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

This patch adds a session-based time filter to the paper krakenbot engine. The `is_session_open` function checks if the current time is within the specified session period. If the session is closed, the `krakenbot_process_order` function will not process any orders and will print a message indicating that the session is closed.
