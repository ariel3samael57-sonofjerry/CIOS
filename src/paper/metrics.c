#include <stdint.h>

static inline double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

static inline double expectancy(double win_rate, double avg_win,
                                double loss_rate, double avg_loss) {
    return (win_rate * avg_win) - (loss_rate * avg_loss);
}

void paper_report_metrics(double gp, double gl, double wr, double aw,
                          double lr, double al, double *pf, double *exp) {
    *pf = profit_factor(gp, gl);
    *exp = expectancy(wr, aw, lr, al);
}
