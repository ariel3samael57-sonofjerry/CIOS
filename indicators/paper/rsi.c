#include "rsi.h"

double rsi_divergence(double *rsi, int rsi_length, double *price, int price_length) {
    if (rsi_length != price_length) {
        return -1; // Error: lengths must match
    }

    int divergence_count = 0;
    for (int i = 1; i < rsi_length; i++) {
        if ((rsi[i] > 70 && price[i] < price[i-1]) || (rsi[i] < 30 && price[i] > price[i-1])) {
            divergence_count++;
        }
    }

    return (double)divergence_count / rsi_length;
}

int rsi_divergence_init(int rsi_length) {
    // Initialize any required state or variables
    return 0; // Success
}

void rsi_divergence_cleanup() {
    // Clean up any resources if necessary
}
