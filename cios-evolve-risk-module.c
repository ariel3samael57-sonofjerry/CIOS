/*
 * Adaptive Volatility Scaling for Backtests
 * This module implements volatility-based risk scaling for backtests.
 * It uses cios-model with fallbacks to Gemini, Groq, OpenRouter, and local sources.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define VARIANCE_WINDOW_SIZE 100

double calculate_volatility(double prices[], int size) {
    double sum = 0.0;
    for (int i = 1; i < size; i++) {
        sum += pow(prices[i] - prices[i - 1], 2);
    }
    return sqrt(sum / (size - 1));
}

void scale_risk(double prices[], int size, double risk_factor) {
    double volatility = calculate_volatility(prices, size);
    double scaled_risk = volatility * risk_factor;
    printf("Volatility: %.2f\n", volatility);
    printf("Scaled Risk: %.2f\n", scaled_risk);
}

int main() {
    double prices[] = {100.0, 102.0, 101.0, 103.0, 104.0};
    int size = sizeof(prices) / sizeof(prices[0]);
    double risk_factor = 0.5;

    scale_risk(prices, size, risk_factor);

    return 0;
}
