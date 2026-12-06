#include "cios-model.h"

// Function to calculate maximum drawdown duration
static double max_drawdown_duration(double *prices, int length) {
    double max_price = prices[0];
    double min_price = prices[0];
    int start_index = 0;
    int end_index = 0;
    int current_start = 0;

    for (int i = 1; i < length; i++) {
        if (prices[i] > max_price) {
            max_price = prices[i];
            current_start = i;
        }
        if (prices[i] < min_price) {
            min_price = prices[i];
            start_index = current_start;
            end_index = i;
        }
    }
    return end_index - start_index;
}

// Function to calculate Calmar ratio
double calmar_ratio(double *prices, int length) {
    double max_drawdown = 0.0;
    double total_return = 0.0;
    double drawdown_start = 0.0;
    double drawdown_end = 0.0;

    for (int i = 1; i < length; i++) {
        if (prices[i] < prices[i - 1]) {
            if (drawdown_start == 0) {
                drawdown_start = prices[i - 1];
            }
        } else {
            if (drawdown_start != 0) {
                drawdown_end = prices[i - 1];
                double drawdown = (drawdown_start - drawdown_end) / drawdown_start;
                if (drawdown > max_drawdown) {
                    max_drawdown = drawdown;
                }
                drawdown_start = 0;
            }
        }
        total_return += prices[i] - prices[i - 1];
    }

    // Calculate annualized returns and drawdowns
    double annualized_return = pow(1 + total_return / prices[0], 1.0 / length);
    double annualized_drawdown = pow(1 + max_drawdown, 1.0 / length);

    return annualized_return / annualized_drawdown;
}
