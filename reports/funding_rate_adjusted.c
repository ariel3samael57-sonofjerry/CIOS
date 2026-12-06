#include "cios.h"

double funding_rate_adjusted_return(double base_return, double funding_rate) {
    return base_return - funding_rate;
}
