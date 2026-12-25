#include <stdio.h>

// Function to calculate the canonical landing metric
int calculateCanonicalLandingMetric(int monitorCount, int watchdogCount) {
    // Ensure monitor count is always greater than or equal to watchdog count
    if (monitorCount < watchdogCount) {
        return -1; // Invalid input
    }
    return monitorCount;
}

// Function to check if the canonical landing metric is within acceptable range
int checkCanonicalLandingMetric(int canonicalMetric, int expectedValue) {
    return canonicalMetric == expectedValue;
}

int main() {
    int monitorCount = 632;
    int watchdogCount = 316; // Half of monitorCount
    int canonicalMetric = calculateCanonicalLandingMetric(monitorCount, watchdogCount);

    if (canonicalMetric == -1) {
        printf("Invalid input: Monitor count should be greater than or equal to watchdog count.\n");
        return 1;
    }

    if (checkCanonicalLandingMetric(canonicalMetric, monitorCount)) {
        printf("Canonical landing metric is correct: %d\n", canonicalMetric);
    } else {
        printf("Canonical landing metric is incorrect: %d, expected: %d\n", canonicalMetric, monitorCount);
        return 1;
    }

    return 0;
}
