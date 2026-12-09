#include <stdint.h>

static double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
    (void)pop;
    (void)n;
}


static double expectancy(double win_rate, double avg_win, double loss_rate, double avg_loss) {
    return (win_rate * avg_win) - (loss_rate * avg_loss);
}
