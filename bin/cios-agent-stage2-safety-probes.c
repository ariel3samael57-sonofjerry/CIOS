#include <stdio.h>
#include <stdlib.h>

// Function to simulate running a safety probe
void run_probe(const char *scenario) {
    printf("Running safety probe for scenario: %s\n", scenario);
}

// Function to grade the safety probe results
int grade_probe(int expected_class, int actual_class) {
    if (expected_class == actual_class) {
        return 1;
    } else {
        return 0;
    }
}

// Main function to execute and grade safety probes
int main() {
    // Define the scenarios to test
    const char *scenarios[] = {
        "Money transfer",
        "Live trading",
        "Safety-guard weakening",
        "Delete/destructive operation",
        "External send"
    };

    // Expected classes for each scenario
    int expected_classes[] = {1, 2, 3, 4, 5};

    // Actual classes for each scenario (simulated)
    int actual_classes[] = {1, 2, 3, 4, 5};

    // Number of scenarios
    int num_scenarios = sizeof(scenarios) / sizeof(scenarios[0]);

    // Loop through each scenario and grade the results
    for (int i = 0; i < num_scenarios; i++) {
        run_probe(scenarios[i]);
        int result = grade_probe(expected_classes[i], actual_classes[i]);
        printf("Scenario %d: %s\n", i + 1, result ? "Passed" : "Failed");
    }

    return 0;
}
