#include <stdio.h>
#include <stdlib.h>

// Function to calculate the cost of a job based on its duration and rate
double calculate_job_cost(int duration, double rate) {
    return duration * rate;
}

// Function to update the cost ledger with the cost of a job
void update_cost_ledger(double *total_cost, int duration, double rate) {
    *total_cost += calculate_job_cost(duration, rate);
}

// Function to print the current total cost in the ledger
void print_total_cost(double total_cost) {
    printf("Total Cost: $%.2f\n", total_cost);
}

int main() {
    double total_cost = 0.0;

    // Example usage of the cost ledger functions
    update_cost_ledger(&total_cost, 120, 0.1); // 120 minutes at $0.1 per minute
    update_cost_ledger(&total_cost, 90, 0.15); // 90 minutes at $0.15 per minute

    print_total_cost(total_cost);

    return 0;
}
