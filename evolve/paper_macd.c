#include "fitness.h"

int paper_macd_crossover(double macd, double sig) {
    if (macd > sig) return 1;
    return 0;
}
static int macd_hist_xover(int prev, int curr) {
	if (prev <= 0 && curr > 0) return 1;
	if (prev >= 0 && curr < 0) return -1;
	return 0;
}
