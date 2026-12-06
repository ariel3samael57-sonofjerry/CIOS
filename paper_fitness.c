#include <stdint.h>
double profit_factor(double gp, double gl) { return gl > 0 ? gp / gl : 0; }
double expectancy(double p, double aw, double al) { return p * aw - (1 - p) * al; }

static inline double paper_expectancy(double wr, double aw, double lr, double al) {
    return wr * aw - lr * al;
}

double paper_fitness_weighted(uint64_t wins, uint64_t losses, double avg_win, double avg_loss) {
    double wr = (double)wins / (wins + losses);
    double lr = 1.0 - wr;
    return paper_expectancy(wr, avg_win, lr, avg_loss);
}
