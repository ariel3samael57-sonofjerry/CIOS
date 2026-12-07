#include <stdio.h>

// Function to calculate rolling beta vs BTC for paper strategy reports
double calculateRollingBeta(double *prices, int count) {
    double sumPrices = 0;
    double sumReturns = 0;
    double sumPriceSquared = 0;
    double sumReturnSquared = 0;
    double sumCrossProduct = 0;

    for (int i = 1; i < count; ++i) {
        double priceChange = prices[i] - prices[i - 1];
        double returnChange = priceChange / prices[i - 1];

        sumPrices += prices[i];
        sumReturns += returnChange;
        sumPriceSquared += prices[i] * prices[i];
        sumReturnSquared += returnChange * returnChange;
        sumCrossProduct += prices[i] * returnChange;
    }

    double numerator = count * sumCrossProduct - sumPrices * sumReturns;
    double denominator = count * sumPriceSquared - sumPrices * sumPrices;

    if (denominator == 0) {
        return 0;
    }

    return numerator / denominator;
}

int main() {
    double prices[] = {100, 102, 101, 103, 104};
    int count = sizeof(prices) / sizeof(prices[0]);
    printf("Rolling Beta vs BTC: %f\n", calculateRollingBeta(prices, count));
    return 0;
}
