#include <math.h>
#include <stdint.h>

typedef struct {
    double returns[100];
    size_t len;
} ReturnSeries;

double compute_sharpe_ratio(const ReturnSeries *series) {
    if (series->len < 2) return 0.0;
    
    double sum = 0.0;
    for (size_t i = 0; i < series->len; i++) {
        sum += series->returns[i];
    }
    double mean = sum / (double)series->len;
    
    double var_sum = 0.0;
    for (size_t i = 0; i < series->len; i++) {
        double diff = series->returns[i] - mean;
        var_sum += diff * diff;
    }
    double variance = var_sum / (double)(series->len - 1);
    double std_dev = sqrt(variance);
    
    if (std_dev < 1e-9) return 0.0;
    
    return mean / std_dev;
}

double fitness_score(const ReturnSeries *series, double risk_weight) {
    double sharpe = compute_sharpe_ratio(series);
    double total_return = 0.0;
    for (size_t i = 0; i < series->len; i++) {
        total_return += series->returns[i];
    }
    
    // Risk-adjusted fitness: blend Sharpe ratio with total return
    // Higher risk_weight emphasizes Sharpe (risk-adjusted) over raw return
    double risk_adjusted = sharpe * risk_weight;
    double raw_component = total_return * (1.0 - risk_weight);
    
    return risk_adjusted + raw_component;
}

double optimize_fitness(const ReturnSeries *series) {
    // Default risk weight: 0.7 (prioritize risk-adjusted returns)
    return fitness_score(series, 0.7);
}
double cios_fitness(double sharpe, double calmar, double w) {
    if (w < 0.0) w = 0.0;
double multi_tf_fitness(double *w, int n) {
  double s = 0.0;
  for (int i = 0; i < n; i++) s += w[i] * (1.0 / (i + 1));
  return s / n;
}
    if (w > 1.0) w = 1.0;
    return w * sharpe + (1.0 - w) * calmar;
}
