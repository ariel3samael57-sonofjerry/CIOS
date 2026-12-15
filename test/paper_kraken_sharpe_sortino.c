#include <stdbool.h>

static double sharpe_sortino(double ret, double rf, double std, double dstd) {
    if (std <= 0.0 || dstd <= 0.0) return 0.0;
    double sharpe = (ret - rf) / std;
    double sortino = (ret - rf) / dstd;
    return (sharpe + sortino) * 0.5;
}

int main(void) {
    double score = sharpe_sortino(0.12, 0.02, 0.15, 0.10);
    if (score > 0.6 && score < 0.7) return 0;
    return 1;
}
