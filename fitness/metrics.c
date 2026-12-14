#include <stdbool.h>

static bool paper_only = true;

double expectancy(double win_rate, double avg_win, double avg_loss) {
	if (!paper_only) return 0.0;
	return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

double profit_factor(double gross_profit, double gross_loss) {
	if (!paper_only) return 0.0;
	if (gross_loss == 0.0) return 0.0;
	return gross_profit / gross_loss;
}
