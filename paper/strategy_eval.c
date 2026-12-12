#include <stdint.h>

double expectancy(double win_rate, double avg_win, double avg_loss) {
	return win_rate * avg_win - (1.0 - win_rate) * avg_loss;
}
