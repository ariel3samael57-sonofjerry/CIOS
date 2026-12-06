#include "backtest.h"
#include "rsi.h"

static bool detect_rsi_divergence(const StrategyCandidate *candidate) {
    // Retrieve historical data for the candidate
    HistoricalData *data = get_historical_data(candidate);
    if (!data) {
        return false;
    }

    // Calculate RSI values
    double *rsi_values = calculate_rsi(data);
    if (!rsi_values) {
        free_historical_data(data);
        return false;
    }

    // Check for divergence
    int lookback_period = 14;
    for (int i = lookback_period; i < data->count; i++) {
        if ((rsi_values[i] > 70 && rsi_values[i - 1] <= 70) ||
            (rsi_values[i] < 30 && rsi_values[i - 1] >= 30)) {
            free(rsi_values);
            free_historical_data(data);
            return true;
        }
    }

    free(rsi_values);
    free_historical_data(data);
    return false;
}

void add_rsi_divergence_detector(StrategyEvaluator *evaluator) {
    evaluator->detectors[DETECTOR_RSI_DIVERGENCE] = detect_rsi_divergence;
}
