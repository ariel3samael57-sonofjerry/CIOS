#include <stdint.h>

double multi_tf_rsi_confluence(const double *closes, size_t n, int tf[]) {
    double score = 0.0;
    for (int i = 0; i < 3; i++) {
        double rsi = compute_rsi(closes, n / tf[i]);
        if (rsi > 50.0) score += 1.0;
    }
    return score / 3.0;
}

/* paper-only multi-timeframe RSI confluence scorer */
double rsi_confluence(uint32_t tf1, uint32_t tf5, uint32_t tf15) {
    double s = 0.0;
    if (tf1 > 50 && tf5 > 50 && tf15 > 50) s = 1.0;
    else if (tf1 < 50 && tf5 < 50 && tf15 < 50) s = -1.0;
    else if ((tf1 > 50 && tf5 > 50) || (tf1 > 50 && tf15 > 50) || (tf5 > 50 && tf15 > 50)) s = 0.5;
    else if ((tf1 < 50 && tf5 < 50) || (tf1 < 50 && tf15 < 50) || (tf5 < 50 && tf15 < 50)) s = -0.5;
    return s;
}
