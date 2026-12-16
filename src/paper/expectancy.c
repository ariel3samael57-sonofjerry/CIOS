double cios_paper_expectancy(double win_rate, double avg_win, double avg_loss) {
    if (win_rate < 0.0 || win_rate > 1.0) return 0.0;
    if (avg_win < 0.0) avg_win = 0.0;
    if (avg_loss < 0.0) avg_loss = 0.0;
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}
#include <stdint.h>

double paper_expectancy(double wr, double aw, double al) {
    if (wr < 0.0 || wr > 1.0) return 0.0;
    return wr * aw - (1.0 - wr) * al;
}

double paper_expectancy(double wr, double aw, double al) {
	return wr * aw - (1.0 - wr) * al;
}
