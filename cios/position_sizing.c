#include <stdint.h>
#include <stddef.h>

typedef struct {
    double volatility;
    double risk_per_trade;
    double max_position_pct;
} SizingParams;

typedef struct {
    double returns[100];
    size_t count;
} ReturnSeries;

static double compute_volatility(const ReturnSeries *series) {
    if (series->count < 2) return 0.0;
    
    double sum = 0.0;
    for (size_t i = 0; i < series->count; i++) {
        sum += series->returns[i];
    }
    double mean = sum / (double)series->count;
    
    double sum_sq = 0.0;
    for (size_t i = 0; i < series->count; i++) {
        double diff = series->returns[i] - mean;
        sum_sq += diff * diff;
    }
    
    double variance = sum_sq / (double)(series->count - 1);
    return variance > 0.0 ? variance : 0.0;
}

static double optimize_position_size(const ReturnSeries *series, double risk_per_trade, double max_position_pct) {
    double vol = compute_volatility(series);
    if (vol <= 0.0) return 0.0;
    
    double target_vol = 0.02;
    double size = target_vol / vol;
    
    double risk_adjusted = risk_per_trade / (vol * 100.0);
    if (risk_adjusted > size) size = risk_adjusted;
    
    if (size > max_position_pct) size = max_position_pct;
    if (size < 0.0) size = 0.0;
    
    return size;
}

typedef struct {
    double start;
    double end;
    double best_size;
    double sharpe;
} WalkForwardResult;

static double compute_sharpe(const ReturnSeries *series, double position_size) {
    if (series->count == 0) return 0.0;
    
    double sum = 0.0;
    for (size_t i = 0; i < series->count; i++) {
        sum += series->returns[i] * position_size;
    }
    double mean = sum / (double)series->count;
    
    double sum_sq = 0.0;
    for (size_t i = 0; i < series->count; i++) {
        double diff = series->returns[i] * position_size - mean;
        sum_sq += diff * diff;
    }
    
    double std_dev = sum_sq > 0.0 ? sum_sq / (double)series->count : 0.0;
    if (std_dev <= 0.0) return 0.0;
    
    return mean / std_dev;
}

WalkForwardResult walk_forward_optimize(const ReturnSeries *full_series, size_t train_size, size_t test_size) {
    WalkForwardResult result = {0.0, 0.0, 0.0, 0.0};
    
    if (full_series->count < train_size + test_size) return result;
    
    ReturnSeries train = {0};
    train.count = train_size;
    for (size_t i = 0; i < train_size; i++) {
        train.returns[i] = full_series->returns[i];
    }
    
    double risk_per_trade = 0.01;
    double max_position_pct = 0.25;
    
    double best_size = optimize_position_size(&train, risk_per_trade, max_position_pct);
    
    ReturnSeries test = {0};
    test.count = test_size;
    for (size_t i = 0; i < test_size; i++) {
        test.returns[i] = full_series->returns[train_size + i];
    }
    
    double sharpe = compute_sharpe(&test, best_size);
    
    result.start = 0.0;
    result.end = (double)(train_size + test_size);
    result.best_size = best_size;
    result.sharpe = sharpe;
    
    return result;
}

int test_position_sizing(void) {
    ReturnSeries series = {0};
    series.count = 10;
    double test_returns[] = {0.01, -0.02, 0.03, -0.01, 0.02, -0.03, 0.01, -0.01, 0.02, -0.02};
    for (size_t i = 0; i < 10; i++) {
        series.returns[i] = test_returns[i];
    }
    
    double vol = compute_volatility(&series);
    if (vol <= 0.0) return 1;
    
    double size = optimize_position_size(&series, 0.01, 0.25);
    if (size <= 0.0 || size > 0.25) return 2;
    
    WalkForwardResult wf = walk_forward_optimize(&series, 7, 3);
    if (wf.best_size <= 0.0) return 3;
    if (wf.sharpe == 0.0) return 4;
    
    return 0;
}

int main(void) {
    int rc = test_position_sizing();
    if (rc != 0) return rc;
    return 0;
}
