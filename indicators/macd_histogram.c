#include <stddef.h>

int macd_histogram_crossover(const double *hist, size_t len) {
	if (len < 2) return 0;
	if (hist[len-2] < 0 && hist[len-1] > 0) return 1;
	if (hist[len-2] > 0 && hist[len-1] < 0) return -1;
	return 0;
}

double macd_histogram(double macd_line, double signal_line) {
    return macd_line - signal_line;
}
