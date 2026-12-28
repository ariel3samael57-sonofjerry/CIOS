#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double expectancy;
    double profit_factor;
    double spread_cost;
    int wins;
    int losses;
} EdgeResult;

EdgeResult evaluate_scalp_variant(const double *signals, int n, double spread) {
    EdgeResult r = {0.0, 0.0, spread, 0, 0};
    if (n <= 0 || signals == 0) return r;

    double gross_profit = 0.0;
    double gross_loss = 0.0;
    double net_pnl = 0.0;

    for (int i = 0; i < n; i++) {
        double s = signals[i];
        if (s > 0.0) {
            double pnl = s - spread;
            net_pnl += pnl;
            if (pnl > 0.0) {
                gross_profit += pnl;
                r.wins++;
            } else {
                gross_loss += -pnl;
                r.losses++;
            }
        } else if (s < 0.0) {
            double pnl = -s - spread;
            net_pnl += pnl;
            if (pnl > 0.0) {
                gross_profit += pnl;
                r.wins++;
            } else {
                gross_loss += -pnl;
                r.losses++;
            }
        }
    }

    r.expectancy = net_pnl / (double)n;
    r.profit_factor = (gross_loss > 0.0) ? (gross_profit / gross_loss) : (gross_profit > 0.0 ? 999.0 : 0.0);
    return r;
}
