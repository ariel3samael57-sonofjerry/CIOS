#include <stdint.h>

double paper_kelly(double win_prob, double net_odds) {
    if (win_prob <= 0.0 || win_prob >= 1.0 || net_odds <= 0.0)
        return 0.0;
    double q = 1.0 - win_prob;
    double f = win_prob - (q / net_odds);
    return f > 0.0 ? f : 0.0;
}
double paper_kelly_vol(double p, double b, double vol) {
	double f = p - (1.0 - p) / b;
	return f / vol;
}
