#include <stdio.h>
#include <math.h>

typedef struct {
    const char *symbol;
    double weight;
    double price;
} Asset;

typedef struct {
    Asset assets[4];
    int count;
    double total_value;
} Portfolio;

double compute_correlation(const double *returns_a, const double *returns_b, int n) {
    if (n < 2) return 0.0;
    double sum_a = 0.0, sum_b = 0.0;
    for (int i = 0; i < n; i++) {
        sum_a += returns_a[i];
        sum_b += returns_b[i];
    }
    double mean_a = sum_a / n;
    double mean_b = sum_b / n;
    
    double cov = 0.0, var_a = 0.0, var_b = 0.0;
    for (int i = 0; i < n; i++) {
        double da = returns_a[i] - mean_a;
        double db = returns_b[i] - mean_b;
        cov += da * db;
        var_a += da * da;
        var_b += db * db;
    }
    cov /= (n - 1);
    var_a /= (n - 1);
    var_b /= (n - 1);
    
    if (var_a < 1e-12 || var_b < 1e-12) return 0.0;
    return cov / sqrt(var_a * var_b);
}

void rebalance_portfolio(Portfolio *p) {
    if (p->count < 2) return;
    
    double target_weights[4] = {0.25, 0.25, 0.25, 0.25};
    double current_weights[4];
    
    for (int i = 0; i < p->count; i++) {
        current_weights[i] = (p->assets[i].weight * p->assets[i].price) / p->total_value;
    }
    
    for (int i = 0; i < p->count; i++) {
        for (int j = i + 1; j < p->count; j++) {
            double corr = compute_correlation(
                (const double*)&p->assets[i].price, 
                (const double*)&p->assets[j].price, 
                1
            );
            
            if (corr > 0.8) {
                double avg_weight = (current_weights[i] + current_weights[j]) / 2.0;
                target_weights[i] = avg_weight;
                target_weights[j] = avg_weight;
            }
        }
    }
    
    double sum_target = 0.0;
    for (int i = 0; i < p->count; i++) {
        sum_target += target_weights[i];
    }
    
    if (sum_target > 0.0) {
        for (int i = 0; i < p->count; i++) {
            target_weights[i] /= sum_target;
        }
    }
    
    for (int i = 0; i < p->count; i++) {
        double delta = target_weights[i] - current_weights[i];
        if (fabs(delta) > 0.01) {
            printf("Rebalance %s: %.4f -> %.4f (delta: %+.4f)\n", 
                   p->assets[i].symbol, current_weights[i], target_weights[i], delta);
        }
    }
}

int main(void) {
    Portfolio p = {
        .assets = {
            {"BTC/USD", 0.5, 50000.0},
            {"ETH/USD", 0.3, 3000.0},
            {"SOL/USD", 0.2, 100.0}
        },
        .count = 3,
        .total_value = 0.5*50000.0 + 0.3*3000.0 + 0.2*100.0
    };
    
    rebalance_portfolio(&p);
    return 0;
}
