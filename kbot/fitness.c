#include <math.h>
#include <stdint.h>

typedef struct {
    double returns[1024];
    size_t count;
} ReturnSeries;

double sharpe_ratio(const ReturnSeries *series) {
    if (series->count < 2) return 0.0;
    
    double sum = 0.0;
    for (size_t i = 0; i < series->count; i++) {
        sum += series->returns[i];
    }
    double mean = sum / (double)series->count;
    
    double var_sum = 0.0;
    for (size_t i = 0; i < series->count; i++) {
        double diff = series->returns[i] - mean;
        var_sum += diff * diff;
    }
    double variance = var_sum / (double)(series->count - 1);
    double std_dev = sqrt(variance);
    
    if (std_dev < 1e-9) return 0.0;
    
    return mean / std_dev;
}

double max_drawdown(const ReturnSeries *series) {
    if (series->count == 0) return 0.0;
    
    double peak = series->returns[0];
    double max_dd = 0.0;
    
    for (size_t i = 0; i < series->count; i++) {
        if (series->returns[i] > peak) {
            peak = series->returns[i];
        }
        double dd = (peak - series->returns[i]) / (fabs(peak) + 1e-9);
        if (dd > max_dd) {
            max_dd = dd;
        }
    }
    
    return max_dd;
}
