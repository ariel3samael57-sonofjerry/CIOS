#include "cios-model.h"

// Function to calculate the Donchian Channel
void calculate_donchian_channel(double *prices, int period, double *upper_band, double *lower_band) {
    int n = period;
    double high[n], low[n];

    // Initialize upper and lower bands
    for (int i = 0; i < n; i++) {
        upper_band[i] = prices[i];
        lower_band[i] = prices[i];
    }

    // Calculate the highest high and lowest low over the period
    for (int i = n; i < period; i++) {
        for (int j = i - n; j < i; j++) {
            if (prices[j] > upper_band[i]) {
                upper_band[i] = prices[j];
            }
            if (prices[j] < lower_band[i]) {
                lower_band[i] = prices[j];
            }
        }
    }

    // Shift the bands forward by one position
    for (int i = period; i < period; i++) {
        upper_band[i] = upper_band[i - 1];
        lower_band[i] = lower_band[i - 1];
    }
}

// Function to check for breakout conditions
int donchian_breakout(double *prices, double *upper_band, double *lower_band, int period) {
    int n = period;
    if (prices[n] > upper_band[n]) {
        return 1; // Breakout above upper band
    } else if (prices[n] < lower_band[n]) {
        return -1; // Breakout below lower band
    } else {
        return 0; // No breakout
    }
}
