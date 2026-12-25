#include <stdio.h>

// Function to calculate the cost of BitVM2 execution
double calculateBitVM2Cost(double jobValue, double feeRate) {
    return jobValue * feeRate;
}

// Function to determine if BitVM2 should be used based on the Lightning threshold
int shouldUseBitVM2(double jobValue, double lightningThreshold) {
    return jobValue > lightningThreshold;
}

// Main function to demonstrate the use of the above functions
int main() {
    double jobValue = 1000.0;
    double feeRate = 0.01;
    double lightningThreshold = 500.0;

    double cost = calculateBitVM2Cost(jobValue, feeRate);
    int useBitVM2 = shouldUseBitVM2(jobValue, lightningThreshold);

    printf("Job Value: %.2f\n", jobValue);
    printf("Fee Rate: %.2f%%\n", feeRate * 100);
    printf("Lightning Threshold: %.2f\n", lightningThreshold);
    printf("BitVM2 Cost: %.2f\n", cost);
    printf("Should Use BitVM2: %s\n", useBitVM2 ? "Yes" : "No");

    return 0;
}
