#include <stdint.h>

double cios_fitness_weight(double sharpe, double ret, double w_sharpe, double w_ret) {
    if (w_sharpe < 0.0) w_sharpe = 0.0;
    if (w_ret < 0.0) w_ret = 0.0;
    double sum = w_sharpe + w_ret;
    if (sum == 0.0) return 0.0;
    return (w_sharpe * sharpe + w_ret * ret) / sum;
}
