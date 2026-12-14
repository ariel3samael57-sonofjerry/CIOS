#include <stdint.h>
double kraken_score(double winrate, double avgwin, double avgloss, double gross_profit, double gross_loss) {
    double expectancy = (winrate * avgwin) - ((1.0 - winrate) * avgloss);
    double pf = (gross_loss > 0.0) ? (gross_profit / gross_loss) : 0.0;
    return expectancy * pf;
}
