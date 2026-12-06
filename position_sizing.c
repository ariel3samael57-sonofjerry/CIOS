#include <stdio.h>
#include <math.h>

double kelly_fraction(double risk_free_rate, double expected_return, double volatility) {
    double numerator = expected_return - risk_free_rate;
    double denominator = volatility * volatility;
    return numerator / denominator;
}

void calculate_position_size(double risk_free_rate, double expected_return, double volatility, double account_balance, double *position_size) {
    double kelly_fraction_value = kelly_fraction(risk_free_rate, expected_return, volatility);
    *position_size = account_balance * kelly_fraction_value;
}
