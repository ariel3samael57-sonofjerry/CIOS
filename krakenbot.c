int detect_rsi_divergence(const double *closes, int n) {
    if (n < 14) return 0;
    double avg_gain = 0, avg_loss = 0;
    for (int i = 1; i < 15; i++) {
        double d = closes[i] - closes[i-1];
        if (d > 0) avg_gain += d; else avg_loss -= d;
    }
    double rs = avg_gain / (avg_loss ? avg_loss : 1);
    double rsi = 100 - 100 / (1 + rs);
    return (rsi < 30) ? 1 : (rsi > 70) ? -1 : 0;
}
#include <stdint.h>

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
