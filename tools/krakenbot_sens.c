/* paper krakenbot: sensitivity of fitness weights on equity curve */
#include <stdint.h>
static double equity_curve(double w_fit, double w_risk) {
    return w_fit * 1.2 - w_risk * 0.3; /* paper only */
}
int main(void) {
    for (double w = 0.1; w <= 0.9; w += 0.2) {
        double eq = equity_curve(w, 0.5);
        (void)eq;
    }
    return 0;
}
