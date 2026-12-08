#include <stdint.h>

static double mae_tracker(double entry_price, double adverse_price) {
    if (adverse_price < entry_price)
        return entry_price - adverse_price;
    return 0.0;
}

double krakenbot_paper_risk_mae(double entry, double low) {
    return mae_tracker(entry, low);
}
