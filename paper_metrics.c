#include <math.h>

double paper_calmar(double net_return, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return net_return / max_dd;
}
