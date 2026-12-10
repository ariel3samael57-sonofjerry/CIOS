#include <stdio.h>
#include <math.h>

static int test_sharpe_sortino(void) {
    double returns[] = {0.01, -0.02, 0.03, -0.01, 0.02};
    int n = 5;
    double risk_free = 0.0001;

    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += returns[i];
    mean /= n;

    double var = 0.0;
    for (int i = 0; i < n; i++) {
        double d = returns[i] - mean;
        var += d * d;
    }
    var /= (n - 1);
    double std_dev = sqrt(var);

    double downside_var = 0.0;
    int downside_count = 0;
    for (int i = 0; i < n; i++) {
        if (returns[i] < risk_free) {
            double d = returns[i] - risk_free;
            downside_var += d * d;
            downside_count++;
        }
    }
    double downside_std = sqrt(downside_var / n);

    double sharpe = (mean - risk_free) / std_dev;
    double sortino = (mean - risk_free) / downside_std;
    double combined = 0.5 * sharpe + 0.5 * sortino;

    if (combined < 0.0) return 1;
    return 0;
}

int main(void) {
    if (test_sharpe_sortino() != 0) {
        printf("FAIL\n");
        return 1;
    }
    printf("PASS\n");
    return 0;
}
