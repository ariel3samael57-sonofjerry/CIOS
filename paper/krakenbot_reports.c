#include <stdint.h>

static double expectancy(double win_rate, double avg_win, double avg_loss) {
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

static double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

void paper_krakenbot_report(double wr, double aw, double al, double gp, double gl) {
    (void)expectancy(wr, aw, al);
    (void)profit_factor(gp, gl);
}
