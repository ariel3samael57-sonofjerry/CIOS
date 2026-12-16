#include <stdint.h>
int macd_crossover(int fast, int slow) { return fast > slow ? 1 : (fast < slow ? -1 : 0); }
bool macd_crossover(double macd, double signal) {
	return macd > signal;
}

#include <stdbool.h>

bool macd_crossover(double macd_line, double signal_line) {
    static double prev_macd = 0.0;
    bool cross = (prev_macd <= signal_line) && (macd_line > signal_line);
    prev_macd = macd_line;
    return cross;
}
#include <math.h>
    if (macd_line > signal_line) return 1.0;
    if (macd_line < signal_line) return -1.0;
    return 0.0;
}

double macd_crossover(double macd_line, double signal_line) {

static double ema(const double *p, int n, int pidx, double alpha) {
    double v = p[pidx];
    for (int i = 1; i < n && pidx - i >= 0; i++)
        v = alpha * p[pidx - i] + (1 - alpha) * v;
    return v;
}

void macd_hist_signal(const double *prices, int len, double *hist, double *sig, int fast, int slow, int sigp) {
    if (len < slow) return;
    double alpha_f = 2.0 / (fast + 1), alpha_s = 2.0 / (slow + 1), alpha_sig = 2.0 / (sigp + 1);
    double macd_line = ema(prices, len, len-1, alpha_f) - ema(prices, len, len-1, alpha_s);
    *sig = ema(&macd_line, 1, 0, alpha_sig); /* single point seed */
    *hist = macd_line - *sig;
}
