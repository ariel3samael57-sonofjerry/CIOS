#include "fitness.h"

static double tx_cost(double vol, double spread) {
    return vol * (0.0005 + spread * 0.1);
}

double fitness_with_slippage(double base, double vol, double spread) {
    double cost = tx_cost(vol, spread);
    return base - cost;
}
