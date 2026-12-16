#include <math.h>

double calmar_ratio(double net_return, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return net_return / max_drawdown;
}

void generate_paper_report(double net_return, double max_drawdown) {
    double calmar = calmar_ratio(net_return, max_drawdown);
}
