#include <stdbool.h>

double paper_risk_var(double* pnl, int n, double conf, bool use_cvar) {
    if (!pnl || n <= 0 || conf <= 0.0 || conf >= 1.0) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += pnl[i];
    double mean = sum / n;
    if (!use_cvar) return mean * (1.0 - conf);
    double tail = 0.0;
    int tc = 0;
    for (int i = 0; i < n; i++) if (pnl[i] < mean) { tail += pnl[i]; tc++; }
    return (tc > 0) ? (tail / tc) : mean;
}
