#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double expectancy;
    double profit_factor;
    int trades;
    bool gate_passed;
} SwingEvidenceResult;

typedef struct {
    double adx_4h;
    double adx_daily;
    double spread_bps;
    double pnl;
} SwingTrade;

static bool is_high_adx(double adx_4h, double adx_daily) {
    return adx_4h >= 25.0 && adx_daily >= 25.0;
}

static double corrected_pnl(double raw_pnl, double spread_bps, double notional) {
    double spread_cost = (spread_bps / 10000.0) * notional;
    return raw_pnl - spread_cost;
}

static double calc_profit_factor(const double* pnls, int n) {
    double gross_profit = 0.0;
    double gross_loss = 0.0;
    for (int i = 0; i < n; i++) {
        if (pnls[i] > 0.0) gross_profit += pnls[i];
        else gross_loss += -pnls[i];
    }
    if (gross_loss == 0.0) {
        return (gross_profit > 0.0) ? 999.0 : 0.0;
    }
    return gross_profit / gross_loss;
}

static double calc_expectancy(const double* pnls, int n) {
    if (n == 0) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += pnls[i];
    return sum / (double)n;
}

SwingEvidenceResult evaluate_swing_evidence(const SwingTrade* trades, int n_trades) {
    SwingEvidenceResult result = {0.0, 0.0, 0, false};
    
    if (n_trades <= 0) return result;

    double* corrected_pnls = (double*)__builtin_alloca(n_trades * sizeof(double));
    int valid_trades = 0;

    for (int i = 0; i < n_trades; i++) {
        if (!is_high_adx(trades[i].adx_4h, trades[i].adx_daily)) {
            continue;
        }
        double notional = 100000.0;
        corrected_pnls[valid_trades] = corrected_pnl(trades[i].pnl, trades[i].spread_bps, notional);
        valid_trades++;
    }

    if (valid_trades == 0) return result;

    result.trades = valid_trades;
    result.expectancy = calc_expectancy(corrected_pnls, valid_trades);
    result.profit_factor = calc_profit_factor(corrected_pnls, valid_trades);

    bool expectancy_positive = result.expectancy > 0.0;
    bool pf_sufficient = result.profit_factor >= 1.3;
    bool min_trades_met = valid_trades >= 50;

    result.gate_passed = expectancy_positive && pf_sufficient && min_trades_met;

    return result;
}

bool is_swing_gate_frozen(const SwingEvidenceResult* result) {
    if (!result) return false;
    return result->gate_passed;
}

int get_swing_stop_reason(const SwingEvidenceResult* result, int current_date_ymd) {
    if (!result) return -1;
    
    if (result->trades >= 50) return 1;
    
    int stop_date = 20270115;
    if (current_date_ymd >= stop_date) return 2;
    
    return 0;
}

void print_swing_evidence(const SwingEvidenceResult* result) {
    if (!result) return;
    
    char buf[256];
    int len = 0;
    
    len += __builtin_snprintf(buf + len, sizeof(buf) - len, "Swing Evidence: ");
    len += __builtin_snprintf(buf + len, sizeof(buf) - len, "Trades=%d ", result->trades);
    len += __builtin_snprintf(buf + len, sizeof(buf) - len, "Expectancy=%.4f ", result->expectancy);
    len += __builtin_snprintf(buf + len, sizeof(buf) - len, "PF=%.4f ", result->profit_factor);
    len += __builtin_snprintf(buf + len, sizeof(buf) - len, "Gate=%s", result->gate_passed ? "PASS" : "FAIL");
    
    __builtin_puts(buf);
}

int main(void) {
    SwingTrade trades[] = {
        {28.5, 26.2, 1.2, 150.0},
        {25.1, 24.8, 1.1, -80.0},
        {30.2, 29.1, 1.3, 220.0},
        {26.7, 25.5, 1.0, 95.0},
        {24.9, 23.8, 1.4, -120.0},
        {27.3, 26.9, 1.2, 180.0},
        {29.8, 28.4, 1.1, 140.0},
        {25.5, 25.2, 1.3, -60.0},
        {31.1, 30.5, 1.0, 250.0},
        {26.2, 25.8, 1.2, 110.0}
    };
    
    int n = sizeof(trades) / sizeof(trades[0]);
    SwingEvidenceResult result = evaluate_swing_evidence(trades, n);
    
    print_swing_evidence(&result);
    
    int stop_reason = get_swing_gate_frozen(&result) ? 0 : get_swing_stop_reason(&result, 20261226);
    if (stop_reason != 0) {
        char msg[64];
        __builtin_snprintf(msg, sizeof(msg), "Stop reason: %d", stop_reason);
        __builtin_puts(msg);
    }
    
    return 0;
}
