#include "fitness.h"
int maxdd_gate(double equity[], int n, double limit) {
    double peak = equity[0], dd = 0.0;
    for (int i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        if (peak - equity[i] > dd) dd = peak - equity[i];
    }
    return dd <= limit;
}
