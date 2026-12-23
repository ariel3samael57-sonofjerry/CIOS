#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double win_rate;
    double avg_win;
    double avg_loss;
} ExpectancyParams;

double cios_expectancy(const ExpectancyParams *p) {
    if (!p) return 0.0;
    if (p->win_rate < 0.0 || p->win_rate > 1.0) return 0.0;
    if (p->avg_win < 0.0 || p->avg_loss < 0.0) return 0.0;

    double loss_rate = 1.0 - p->win_rate;
    return (p->win_rate * p->avg_win) - (loss_rate * p->avg_loss);
}

bool cios_expectancy_valid(const ExpectancyParams *p) {
    if (!p) return false;
    if (p->win_rate < 0.0 || p->win_rate > 1.0) return false;
    if (p->avg_win < 0.0 || p->avg_loss < 0.0) return false;
    return true;
}
